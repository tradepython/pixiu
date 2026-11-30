import contextlib
import io
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from pixiu.chart.backtest_report import (ReportConfigurationError, plan_report, prepare_templates,
                                         write_backtest_report)
from pixiu.chart.report_capture import ReportCapture
from pixiu.chart.report_columns import decode_chart, json_chunks
from pixiu.main import MainApp, main
from pixiu.pxtester import PXTester


REPO = Path(__file__).resolve().parents[1]
CONFIG = REPO / 'samples' / 'chart_demo.json'
EA = REPO / 'samples' / 'chart_demo_ea.py'
CASE = 'chartDemoUSDCHF'


def embedded(text, node):
    match = re.search(rf'<script id="{node}" type="application/json">(.*?)</script>', text, re.S)
    return json.loads(match[1])


def test_report_templates_seed_only_user_example(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    presets = prepare_templates()
    root = tmp_path / '.pixiu' / 'report-templates'
    assert sorted(item.name for item in root.iterdir()) == ['starter-review']
    assert sorted(item.name for item in (root / 'starter-review').iterdir()) == ['index.html', 'style.css', 'template.json']
    assert set(presets['presets']) == {'review', 'compact'}
    assert presets['initial']['template'] == 'review'
    assert presets['initial']['theme'] == 'dark' and presets['initial']['language'] == 'en'
    assert prepare_templates('compact')['initial']['theme'] == 'dark'
    assert prepare_templates('compact')['initial']['indicators'] == []
    example = root / 'starter-review' / 'index.html'
    example.write_text(example.read_text().replace('My Backtest Review', 'My Custom Review'))
    assert 'My Custom Review' in prepare_templates('starter-review')['body']
    layout = tmp_path / 'layout.json'
    layout.write_text(json.dumps({'schema': 'pixiu-report-layout-v1', 'template': 'compact', 'theme': 'dark'}))
    custom = prepare_templates('starter-review', layout_path=layout)
    assert custom['initial']['template'] == 'compact'
    assert custom['initial']['theme'] == 'dark'
    assert custom['id'] == 'starter-review'
    assert 'My Custom Review' not in prepare_templates()['body']
    example.unlink()
    prepare_templates()
    assert not example.exists()


@pytest.mark.parametrize('fragment,stylesheet', [
    ('<main></main>', ''),
    ('<section data-pixiu-slot="summary"></section>' * 2, ''),
    ('<iframe></iframe>', ''),
    (None, '@import "theme.css";'),
    (None, '.layout { display: none; }'),
])
def test_invalid_template_is_rejected(tmp_path, fragment, stylesheet):
    folder = tmp_path / 'test-template'
    folder.mkdir()
    (folder / 'template.json').write_text(json.dumps({'schema': 'pixiu-report-template-v1', 'id': 'test-template',
                                                      'name': 'Test', 'layout_preset': 'review'}))
    (folder / 'index.html').write_text(fragment if fragment is not None else ''.join(
        f'<section data-pixiu-slot="{item}"></section>' for item in ('summary', 'chart', 'orders')))
    (folder / 'style.css').write_text(stylesheet)
    with pytest.raises(ReportConfigurationError):
        prepare_templates('test-template', template_dir=tmp_path)


def test_template_directory_override_does_not_initialize_home(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path / 'home'))
    prepare_templates(template_dir=tmp_path)
    assert not (tmp_path / 'home').exists()
    with pytest.raises(ReportConfigurationError, match='Unknown report template'):
        prepare_templates('starter-review', template_dir=tmp_path)
    with pytest.raises(ReportConfigurationError, match='Multiple tests'):
        plan_report(tmp_path / 'single.html', ['one', 'two'])


@pytest.mark.parametrize('theme', ['light', 'dark', 'midnight', 'paper', 'terminal'])
def test_report_layout_accepts_each_builtin_theme(tmp_path, theme):
    layout = tmp_path / 'layout.json'
    layout.write_text(json.dumps({'schema': 'pixiu-report-layout-v1', 'template': 'review', 'theme': theme}))
    prepared = prepare_templates(template_dir=tmp_path, layout_path=layout)
    assert prepared['initial']['theme'] == theme
    assert prepared['themes'][theme]['colors']['up'] != prepared['themes'][theme]['colors']['down']


def test_report_layout_rejects_unknown_theme(tmp_path):
    layout = tmp_path / 'layout.json'
    layout.write_text(json.dumps({'schema': 'pixiu-report-layout-v1', 'template': 'review', 'theme': 'unknown'}))
    with pytest.raises(ReportConfigurationError, match='Unknown report theme'):
        prepare_templates(template_dir=tmp_path, layout_path=layout)


def test_report_languages_discovered_and_configurable(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    directory = tmp_path / '.pixiu' / 'report-locales'
    directory.mkdir(parents=True)
    (directory / 'fr.json').write_text('{"name":"Francais","messages":{"theme":"Theme FR"}}')
    (directory / 'zh-CN.json').write_text('{"name":"Chinese","messages":{"language":"Override"}}')
    (directory / 'invalid.json').write_text('{"name":"Invalid","messages":{"theme":9}}')
    layout = tmp_path / 'layout.json'
    layout.write_text('{"schema":"pixiu-report-layout-v1","template":"review","language":"fr"}')
    prepared = prepare_templates(template_dir=tmp_path, layout_path=layout)
    assert prepared['initial']['language'] == 'fr'
    assert set(prepared['locales']) == {'en', 'zh-CN', 'fr'}
    assert prepared['locales']['fr']['messages'] == {'theme': 'Theme FR'}
    messages = prepared['locales']['zh-CN']['messages']
    assert messages['language'] == 'Override'
    assert set(prepared['locales']['en']['messages']) <= messages.keys()
    layout.write_text('{"schema":"pixiu-report-layout-v1","template":"review","language":"de"}')
    with pytest.raises(ReportConfigurationError, match='Unknown report language'):
        prepare_templates(template_dir=tmp_path, layout_path=layout)


def _config(folder, commission=0, scenario=None):
    config = json.loads(CONFIG.read_text())
    main = config['tests'][CASE]
    main['tick_data'] = str(REPO / 'tests' / 'usdchf_m1_20210315-0415.csv')
    main['commission'] = commission
    if scenario is not None:
        main['scenario'] = scenario
    config['tests']['second-case'] = main.copy()
    path = folder / 'config.json'
    path.write_text(json.dumps(config))
    return path


def _legacy_ea(folder):
    path = folder / 'legacy.py'
    path.write_text("""step = LoadData('step') or 0
if step == 0:
    err, result = Buy(0.04, comment='private-test-comment', tags={'probe': 'private-test-tag'})
    assert err == 0
    SaveData('uid', result['order_uid'])
elif step == 1:
    uid = LoadData('uid')
    err, result = ModifyOrder(uid, stop_loss=Bid() - 0.001)
    assert err == 0
    err, result = CloseOrder(uid, volume=0.02)
    assert err == 0
SaveData('step', step + 1)
""")
    return path


def _run_direct(config, script, capture):
    updates = []
    def save_message(raw):
        payload = json.loads(raw)
        if payload['cmd'] == 'update_data':
            updates.append(payload['data']['price'])
    runner = PXTester(str(config), CASE, str(script), print_log_type=['report'],
                      tester_graph_server=SimpleNamespace(send_message=save_message),
                      runtime_options={'tick_max_index': 6, 'explain_enabled': False})
    if capture:
        runner._offline_recorder = ReportCapture()
    with contextlib.redirect_stdout(io.StringIO()):
        runner.execute('', sync=True)
    return runner, updates


def test_recording_preserves_native_and_live_data_for_a_legacy_ea(tmp_path):
    config = _config(tmp_path)
    script = _legacy_ea(tmp_path)
    plain, plain_live = _run_direct(config, script, False)
    captured, live = _run_direct(config, script, True)
    report = captured._offline_recorder.build(captured, {'run_id': 'run', 'case_id': 'case'}, CASE)
    assert plain.context.get_error()[0] == captured.context.get_error()[0] == 0
    assert live == plain_live
    assert captured.context.account_logs == plain.context.account_logs
    assert captured.context.order_logs == plain.context.order_logs
    assert json.dumps(captured.context.report) == json.dumps(plain.context.report)
    assert report['schema'] == 'pixiu-backtest-report-v1'
    assert report['chart']['version'] == 'pixiu-chart-v1'
    chart = decode_chart(report)
    assert len(chart['frames']) == 6
    assert len(chart['account']) == 7
    assert chart['account'][-1]['phase'] == 'settlement'
    assert chart['account'][-1]['time'] == chart['frames'][-1]['time']
    opened, modified, closed, remainder, terminal = report['executions']
    assert (opened['effect'], modified['type'], closed['effect'], remainder['type'], terminal['reason']) == (
        'open', 'modify', 'close', 'continuation', 'test_end_liquidation')
    assert remainder['from_uid'] == closed['order_uid']
    assert remainder['order_uid'] == terminal['order_uid']
    assert closed['volume'] == terminal['volume'] == '0.02'
    assert report['settlement']['terminal_fill_ids'] == [terminal['fill_id']]
    assert report['native_report']['max_drawdown']['value'] == plain.context.report['max_drawdown']['value']
    assert 'private-test-' not in ''.join(json_chunks(report))
    assert report['derived_report']['net_excluding_terminal']['status'] == 'available'


def test_unverified_costs_remain_unavailable(tmp_path):
    runner, _ = _run_direct(_config(tmp_path, commission=1), _legacy_ea(tmp_path), True)
    report = runner._offline_recorder.build(runner, {'run_id': 'run', 'case_id': 'case'}, CASE)
    closes = [e for e in report['executions'] if e.get('effect') == 'close']
    assert closes and all(e['pnl']['net'] is None for e in closes)
    assert report['derived_report']['terminal_net']['value'] is None
    assert report['derived_report']['net_excluding_terminal']['value'] is None


def test_no_orders_with_scenario_preserves_matching_view(tmp_path):
    config = _config(tmp_path, scenario={'events': [
        {'action': 'mutate_tick', 'at_tick': 1, 'params': {'close': 0.95, 'high': 0.96}},
        {'action': 'mutate_tick', 'at_tick': 1, 'phase': 'post_tick', 'params': {'close': 0.94}},
    ]})
    script = tmp_path / 'quiet.py'
    script.write_text('pass\n')
    runner, _ = _run_direct(config, script, True)
    report = runner._offline_recorder.build(runner, {'run_id': 'run', 'case_id': 'case'}, CASE)
    assert not report['executions']
    assert report['native_report']['total_trades']['value'] == 0
    assert report['market']['datasets'][0]['source'] == 'scenario_effective'
    assert report['market']['datasets'][0]['view'] == 'matching'
    assert decode_chart(report)['frames'][1]['close'] == 0.95
    assert runner.tick_info[1]['c'] == 0.94


def test_column_round_trip_preserves_plot_precision_visibility_and_order(tmp_path):
    config = _config(tmp_path)
    runner, _ = _run_direct(config, _legacy_ea(tmp_path), True)
    precise = float.fromhex('0x1.0000000000001p+0')
    runner.context.charts_data.extend([
        {'cn': 'default', 'time': 1710000120, 'data': {'primary': {'time': 1710000060, 'value': precise}, 'shared': 7}},
        {'cn': 'default', 'time': 1710000130, 'data': {'primary': {'time': 1710000000, 'value': -0.0}, 'shared': 8}},
        {'cn': 'default', 'time': 1710000140, 'data': {'primary': {'time': 1710000060, 'value': 2.5}, 'shared': 9}},
        {'cn': 'default', 'time': 1710000150, 'data': {'not_finite': float('nan')}},
    ])
    captured = runner._offline_recorder.build(runner, {'run_id': 'run', 'case_id': 'case'}, CASE)
    assert not captured['chart']['frames'] and not captured['chart']['account'] and not captured['chart']['orders']
    packed = json.loads(''.join(json_chunks(captured)))
    assert packed['chart_columns']['version'] == 'pixiu-report-columns-v1'
    projected = decode_chart(packed)
    primary, shared = projected['series']
    assert [p['time'] for p in primary['data']] == [1710000000, 1710000060, 1710000060]
    assert [p['available_time'] for p in primary['data']] == [1710000130, 1710000120, 1710000140]
    assert math.copysign(1, primary['data'][0]['value']) == -1
    assert primary['data'][1]['value'] == precise
    shared_wire = packed['chart_columns']['series'][shared['id']]
    assert shared_wire['available_time'] == shared_wire['time']
    assert len(projected['account']) == len(runner.context.account_logs) == 7
    for original, decoded in zip(runner.context.account_logs, projected['account']):
        assert all(original[key] == decoded[key] for key in ('equity', 'balance', 'free_margin', 'profit', 'margin'))
    assert len(projected['orders']) == 4
    assert len(packed['executions']) == 5


@pytest.fixture
def report_cli(tmp_path):
    config, script = _config(tmp_path), _legacy_ea(tmp_path)
    env = {**os.environ, 'HOME': str(tmp_path), 'PYTHONPATH': str(REPO)}
    base = [sys.executable, '-m', 'pixiu', 'test', '-c', str(config), '-s', str(script), '--max-tick', '6']

    def cli(*args):
        result = subprocess.run(base + list(args), cwd=tmp_path, env=env, text=True, capture_output=True, timeout=60)
        assert result.returncode == 0, result.stderr
        return result.stdout

    return cli


def test_fast_profile_and_explicit_cli_exports(tmp_path, report_cli):
    storage = tmp_path / 'pxdata'
    storage.mkdir()
    (storage / '_pixiu_data.json').write_text('{"version":"0.1.0","tags":{}}')

    def cli(*args):
        return report_cli('--fast', *args)

    log = cli('-m', 'false', '-n', CASE, '-t', 'without')
    assert 'Chart report:' not in log
    assert not (storage / 'reports').exists()
    assert not (tmp_path / '.pixiu').exists()
    log = cli('-m', 'false', '-n', CASE, '--chart-report', 'single.html', '--report-template', 'starter-review', '-t', 'single')
    assert 'Chart report:' in log
    single = (tmp_path / 'single.html').read_text()
    assert 'data-pixiu-template="starter-review"' in single
    log = cli('-m', 'true', '-n', CASE, 'second-case', '--chart-report', 'out', '--report-template', 'compact', '-t', 'multiple')
    assert 'Chart comparison:' in log
    comparison = (tmp_path / 'out' / 'index.html').read_text()
    assert 'cases/case-001.html' in comparison and 'cases/case-002.html' in comparison
    assert 'pixiu-backtest-data' not in comparison
    multi = (tmp_path / 'out' / 'cases' / 'case-001.html').read_text()
    assert 'data-pixiu-template="compact"' in multi
    for text in (single, multi):
        display = embedded(text, 'pixiu-report-layouts')
        assert set(display['presets']) == {'review', 'compact'}
        assert set(display['themes']) == {'light', 'dark', 'midnight', 'paper', 'terminal'}
        assert {'en', 'zh-CN'} <= display['locales'].keys()
        assert 'src=' not in text and 'private-test-' not in text
    a = embedded(single, 'pixiu-backtest-data')
    b = embedded(multi, 'pixiu-backtest-data')
    assert a['executions'] == b['executions']
    assert a['chart'] == b['chart']
    assert a['chart_columns'] == b['chart_columns']
    assert a['native_report'] == b['native_report']
    saved = json.loads((storage / '_pixiu_data.json').read_text())['tags']
    assert json.dumps(saved['without']['result'][CASE]) == json.dumps(saved['single']['result'][CASE])
    assert json.dumps(saved['without']['result'][CASE]) == json.dumps(saved['multiple']['result'][CASE])


def test_normal_cli_exports_by_default_for_serial_and_parallel_tests(tmp_path, report_cli):
    root = tmp_path / 'pxdata' / 'reports'

    def printed_paths(log, label):
        return [Path(line[len(label):]) for line in log.splitlines() if line.startswith(label)]

    log = report_cli('-m', 'false', '-n', CASE)
    [single] = printed_paths(log, 'Chart report: ')
    assert single.is_absolute() and single.name == 'index.html'
    saved_single = single.read_text()
    report = embedded(saved_single, 'pixiu-backtest-data')
    assert single == root / report['run']['run_id'] / 'index.html'
    assert 'data-pixiu-template="review"' in saved_single
    assert 'Opening Pixiu live chart' not in log

    log = report_cli('-m', 'true', '-n', CASE, 'second-case', '--report-template', 'compact')
    [comparison] = printed_paths(log, 'Chart comparison: ')
    case_paths = printed_paths(log, 'Chart report: ')
    assert comparison.parent != single.parent and comparison.parent.parent == root
    assert comparison.name == 'index.html'
    assert case_paths == [comparison.parent / 'cases' / f'case-{i:03d}.html' for i in (1, 2)]
    for case_path in case_paths:
        assert case_path.relative_to(comparison.parent).as_posix() in comparison.read_text()
        detail = case_path.read_text()
        assert 'data-pixiu-template="compact"' in detail
        batch_report = embedded(detail, 'pixiu-backtest-data')
        assert batch_report['run']['run_id'] == comparison.parent.name
        for key in ('executions', 'native_report', 'chart_columns', 'settlement'):
            assert report[key] == batch_report[key]
    assert single.read_text() == saved_single

    log = report_cli('-m', 'false', '-n', CASE, '--no-chart-report')
    assert not printed_paths(log, 'Chart report: ')
    assert set(root.iterdir()) == {single.parent, comparison.parent}


@pytest.mark.parametrize(('options', 'offline', 'live'), [
    ([], True, False),
    (['-g', 'http://127.0.0.1:8051'], True, True),
    (['-g', 'http://127.0.0.1:8051', '--no-chart-report'], False, True),
])
def test_only_live_graph_option_opens_browser(monkeypatch, tmp_path, options, offline, live):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setattr(sys, 'argv', ['pixiu', 'test', '-c', 'unused.json', '-n', CASE, '-s', 'unused.py',
                                     '-m', 'false', *options])
    queue = object()
    with contextlib.ExitStack() as mocks:
        mocks.enter_context(patch('pixiu.main.Manager', return_value=SimpleNamespace(Queue=lambda: queue)))
        start = mocks.enter_context(patch.object(MainApp, 'start_sp'))
        server = mocks.enter_context(patch('pixiu.main.PixiuChartLiveServer'))
        browser = mocks.enter_context(patch('pixiu.main.webbrowser.open'))
        main()
    assert hasattr(start.call_args.args[0], 'offline_report') == offline
    if live:
        assert start.call_args.args[2] is queue
        server.assert_called_once_with(queue, host='127.0.0.1', port=8051)
        server.return_value.start.assert_called_once()
        server.return_value.stop.assert_called_once()
        browser.assert_called_once_with('http://127.0.0.1:8051/')
    else:
        server.assert_not_called()
        browser.assert_not_called()


@pytest.mark.parametrize('mode', ['exec', 'compare', 'optimize'])
def test_non_backtest_cli_commands_do_not_plan_offline_exports(monkeypatch, mode):
    base = ['pixiu', 'test', '-c', 'unused.json', '-n', CASE, '-m', 'false']
    commands = {
        'exec': [*base, '-s', 'unused.py', '-x', 'command'],
        'compare': [*base, '-t', 'saved', '-r', 'baseline'],
        'optimize': ['pixiu', 'optimize', '-c', 'unused.json', '-o', 'unused', '-m', 'default'],
    }
    monkeypatch.setattr(sys, 'argv', commands[mode])
    with contextlib.ExitStack() as mocks:
        mocks.enter_context(patch('pixiu.main.Manager'))
        plan = mocks.enter_context(patch('pixiu.main.plan_report'))
        optimizer = mocks.enter_context(patch('pixiu.main.EAOptimizer'))
        start = mocks.enter_context(patch.object(MainApp, 'start_sp'))
        compare = mocks.enter_context(patch.object(MainApp, 'compare_result'))
        main()
    plan.assert_not_called()
    if mode == 'exec':
        start.assert_called_once()
    elif mode == 'compare':
        compare.assert_called_once()
    else:
        optimizer.return_value.optimize.assert_called_once_with(options={'mode': 'default'})


def test_export_failure_does_not_change_engine_result(tmp_path):
    config = _config(tmp_path)
    script = _legacy_ea(tmp_path)
    case = {'run_id': 'run', 'case_id': 'case', 'path': str(tmp_path / 'out.html'),
            'template': prepare_templates(template_dir=tmp_path)}
    app = MainApp(SimpleNamespace(action_name='test', datafile='test.json', tag='test'))
    native = SimpleNamespace(value='')
    with patch('pixiu.main.write_backtest_report', side_effect=OSError('Disk unavailable')):
        with contextlib.redirect_stdout(io.StringIO()):
            row = app.run_tester(str(config), CASE, str(script), None, ['report'], native, None, None, None,
                                 False, {'tick_max_index': 6}, case)
    assert row['status'] == 'failed' and 'Disk unavailable' in row['error']
    assert json.loads(native.value)['errid'] == 0
    assert not (tmp_path / 'out.html').exists()


def test_atomic_export_preserves_previous_file_on_invalid_report(tmp_path):
    output = tmp_path / 'report.html'
    output.write_text('previous')
    template = prepare_templates(template_dir=tmp_path)
    with pytest.raises(ValueError):
        write_backtest_report({'run': {'name': 'Test'}, 'invalid': float('nan')}, template, output)
    assert output.read_text() == 'previous'
    assert list(tmp_path.iterdir()) == [output]


def test_directory_export_does_not_replace_concurrent_report(tmp_path):
    target = tmp_path / 'batch'
    cases, index = plan_report(target, ['test'], template_dir=tmp_path)
    assert index is None and not cases['test']['replace']
    target.mkdir()
    output = target / 'index.html'
    output.write_text('previous')
    with pytest.raises(FileExistsError):
        write_backtest_report({'run': {'name': 'Test'}}, cases['test']['template'], output, replace=False)
    assert output.read_text() == 'previous'
