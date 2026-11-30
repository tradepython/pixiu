"""Offline report preparation, validation and atomic export."""

import html
import json
import math
import os
import re
import secrets
import tempfile
import uuid
from html.parser import HTMLParser
from pathlib import Path

from .viewer import _safe_script_json
from .report_columns import json_chunks


SCHEMA = 'pixiu-backtest-report-v1'
LAYOUT_SCHEMA = 'pixiu-report-layout-v1'
TEMPLATE_SCHEMA = 'pixiu-report-template-v1'
ROOT = Path(__file__).with_name('templates')
BUILTINS = ('review', 'compact')
THEME_COLORS = frozenset('bg panel ink muted line accent negative masthead masthead-ink up down entry exit '
                         'equity balance drawdown series-1 series-2 series-3 series-4'.split())
ID = re.compile(r'[a-z][a-z0-9-]{0,63}\Z')
SLOT_REQUIRED = {'summary', 'chart', 'orders'}
SLOTS = SLOT_REQUIRED | {'timeline', 'settings'}
TAGS = {'article', 'aside', 'div', 'em', 'footer', 'h1', 'h2', 'h3', 'header', 'li',
        'main', 'ol', 'p', 'section', 'small', 'span', 'strong', 'ul'}


class ReportConfigurationError(ValueError):
    pass


def _read(path, limit):
    if path.is_symlink() or not path.is_file():
        raise ReportConfigurationError(f'Expected a regular file: {path.name}')
    with path.open('rb') as stream:
        content = stream.read(limit + 1)
    if len(content) > limit:
        raise ReportConfigurationError(f'File too large: {path.name}')
    return content.decode('utf-8')


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ReportConfigurationError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def _invalid_constant(value):
    raise ReportConfigurationError(f'Invalid JSON number: {value}')


def _load_json(path, limit):
    return json.loads(_read(path, limit), object_pairs_hook=_unique, parse_constant=_invalid_constant)


class _TemplateHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.slots = set()
        self.output = []
        self.nodes = 0

    def handle_starttag(self, tag, attrs):
        self.nodes += 1
        if tag not in TAGS or self.nodes > 2000 or len(self.stack) >= 32 or self._in_slot():
            raise ReportConfigurationError(f'Invalid template element: {tag}')
        safe = []
        seen = set()
        for name, value in attrs:
            if name in seen or value is None:
                raise ReportConfigurationError(f'Invalid template attribute: {name}')
            seen.add(name)
            if name == 'data-pixiu-slot':
                if value not in SLOTS or value in self.slots:
                    raise ReportConfigurationError(f'Unknown or duplicate template slot: {value}')
                self.slots.add(value)
            elif name == 'class':
                if not re.fullmatch(r'[a-zA-Z0-9_ -]{1,200}', value) or any(
                        token.startswith('px-') for token in value.split()):
                    raise ReportConfigurationError('Invalid template class')
            elif name != 'aria-label':
                raise ReportConfigurationError(f'Invalid template attribute: {name}')
            safe.append(f' {name}="{html.escape(value, quote=True)}"')
        self.stack.append((tag, 'data-pixiu-slot' in seen))
        self.output.append('<' + tag + ''.join(safe) + '>')

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1][0] != tag:
            raise ReportConfigurationError(f'Unbalanced template element: {tag}')
        self.stack.pop()
        self.output.append(f'</{tag}>')

    def _in_slot(self):
        return bool(self.stack and self.stack[-1][1])

    def handle_data(self, data):
        if self._in_slot() and data.strip():
            raise ReportConfigurationError('Template slots must be empty')
        self.output.append(html.escape(data, quote=False))

    def _reject_markup(self, *_):
        raise ReportConfigurationError('Only a static HTML body fragment is supported')

    handle_decl = unknown_decl = handle_pi = handle_startendtag = _reject_markup

    def finish(self):
        self.close()
        if self.stack or not SLOT_REQUIRED <= self.slots:
            raise ReportConfigurationError('Unbalanced template or missing summary, chart or orders slot')
        return ''.join(self.output)


_CSS_VALUE = {
    'color': r'#[\da-fA-F]{3,8}|[a-zA-Z]{1,24}',
    'background-color': r'#[\da-fA-F]{3,8}|[a-zA-Z]{1,24}',
    'border-color': r'#[\da-fA-F]{3,8}|[a-zA-Z]{1,24}',
    'font-weight': r'normal|bold|[1-9]00',
    'text-align': r'left|right|center|start|end',
    'display': r'block|grid|flex',
    'grid-template-columns': r'[1-9][0-9]?fr(?: +[1-9][0-9]?fr){0,3}',
    'flex-wrap': r'wrap|nowrap',
    'align-items': r'start|center|end|stretch',
}
_CSS_VALUE.update({name: r'(?:0|(?:\d{1,3}(?:\.\d{1,2})?)(?:px|rem|em|%))(?: +(?:0|\d{1,3}(?:\.\d{1,2})?(?:px|rem|em|%))){0,3}'
                   for name in ('padding', 'margin', 'gap', 'font-size', 'border-radius', 'max-width')})


def _template_css(source):
    # Parse a deliberately small grammar and emit only validated tokens.
    output = []
    source = re.sub(r'/\*[^*]*(?:\*+[^*/][^*]*)*\*+/', '', source).strip()
    rule = re.compile(r'\.([a-zA-Z][\w-]{0,79})\s*\{([^{}]*)\}\s*', re.ASCII)
    pos = 0
    while pos < len(source):
        match = rule.match(source, pos)
        if not match or len(output) >= 128 or match[1].startswith('px-'):
            raise ReportConfigurationError('Template CSS only supports simple local class rules')
        declarations = []
        for decl in match[2].split(';'):
            if not decl.strip():
                continue
            key, sep, value = decl.partition(':')
            key, value = key.strip(), value.strip()
            if not sep or key not in _CSS_VALUE or not re.fullmatch(_CSS_VALUE[key], value, re.ASCII):
                raise ReportConfigurationError(f'Invalid template CSS property: {key}')
            declarations.append(f'{key}:{value}')
        output.append(f'[data-pixiu-template] .{match[1]}{{' + ';'.join(declarations) + '}')
        pos = match.end()
    return '\n'.join(output)


def _identifier(value):
    return isinstance(value, str) and bool(ID.fullmatch(value))


def _themes():
    themes = _load_json(ROOT / 'themes.json', 16 * 1024)
    if not isinstance(themes, dict) or not {'light', 'dark'} <= themes.keys():
        raise ReportConfigurationError('Invalid installed report themes')
    for key, theme in themes.items():
        if (not _identifier(key) or not isinstance(theme, dict) or theme.keys() != {'name', 'scheme', 'colors'} or
                not isinstance(theme['name'], str) or not 1 <= len(theme['name']) <= 64 or
                theme['scheme'] not in ('light', 'dark') or not isinstance(theme['colors'], dict) or
                theme['colors'].keys() != THEME_COLORS or
                not all(isinstance(value, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', value)
                        for value in theme['colors'].values())):
            raise ReportConfigurationError('Invalid installed report theme')
    return themes


def _locales(user_dir):
    def read(path):
        data = _load_json(path, 48 * 1024)
        if (not re.fullmatch(r'[a-z]{2,3}(?:-[A-Za-z0-9]{2,8}){0,3}', path.stem) or
                not isinstance(data, dict) or data.keys() != {'name', 'messages'} or
                not isinstance(data['name'], str) or not 1 <= len(data['name'].strip()) <= 64 or
                not isinstance(data['messages'], dict) or len(data['messages']) > 512 or
                not all(re.fullmatch(r'[a-z][a-zA-Z0-9_.-]{0,95}', key) and isinstance(msg, str) and 0 < len(msg) <= 512
                        for key, msg in data['messages'].items())):
            raise ReportConfigurationError('Invalid report language file')
        return data

    installed = ROOT / 'locales'
    locales = {path.stem: read(path) for path in sorted(installed.glob('*.json'))}
    if 'en' not in locales:
        raise ReportConfigurationError('Missing installed English report language')
    if not user_dir.is_symlink():
        for path in sorted(user_dir.glob('*.json'))[:24]:
            try:
                data = read(path)
            except (OSError, ValueError, RecursionError):
                print(f'Warning: ignored invalid report language file: {path.name!r}')
                continue
            previous = locales.get(path.stem, {'messages': {}})
            locales[path.stem] = {**data, 'messages': {**previous['messages'], **data['messages']}}
    return locales


def _layout(raw, presets, themes, locales, complete=False):
    if not isinstance(raw, dict) or raw.get('schema') != LAYOUT_SCHEMA or raw.get('template') not in BUILTINS:
        raise ReportConfigurationError('Unknown report layout schema or preset')
    required = {'schema', 'template', 'theme', 'panes', 'indicators', 'summary_cards'}
    if raw.keys() - (required | {'language'}) or (complete and not required <= raw.keys()):
        raise ReportConfigurationError('Invalid report layout fields')
    layout = {'language': 'en', **presets.get(raw['template'], {}), **raw}
    if not isinstance(layout['theme'], str) or layout['theme'] not in themes:
        raise ReportConfigurationError('Unknown report theme')
    if not isinstance(layout['language'], str) or layout['language'] not in locales:
        raise ReportConfigurationError('Unknown report language')
    for key in ('panes', 'indicators', 'summary_cards'):
        if not isinstance(layout[key], list) or len(layout[key]) > 32:
            raise ReportConfigurationError(f'Invalid layout list: {key}')
    panes = {}
    for pane in layout['panes']:
        if (not isinstance(pane, dict) or pane.keys() != {'id', 'role', 'visible', 'height_ratio'} or
                not _identifier(pane['id']) or pane['id'] in panes or
                pane['role'] not in ('price', 'account', 'indicator') or type(pane['visible']) is not bool or
                type(pane['height_ratio']) not in (int, float) or not 0 < pane['height_ratio'] <= 1):
            raise ReportConfigurationError('Invalid pane layout')
        panes[pane['id']] = pane
    if not any(pane['role'] == 'price' and pane['visible'] for pane in panes.values()):
        raise ReportConfigurationError('Layout requires a visible price pane')
    indicators = set()
    for item in layout['indicators']:
        if (not isinstance(item, dict) or item.keys() != {'id', 'formula', 'formula_version', 'pane_id', 'dataset', 'params'} or
                not _identifier(item['id']) or item['id'] in indicators or
                item['formula'] not in ('sma', 'ema', 'rsi') or item['formula_version'] != '1' or
                not isinstance(item['pane_id'], str) or item['pane_id'] not in panes or
                not _identifier(item['dataset']) or not isinstance(item['params'], dict) or
                item['params'].keys() != {'period'} or type(item['params']['period']) is not int or
                not 2 <= item['params']['period'] <= 10000):
            raise ReportConfigurationError('Invalid indicator layout')
        indicators.add(item['id'])
    if not all(isinstance(item, str) and re.fullmatch(r'[a-z][a-z0-9_]{0,63}', item)
               for item in layout['summary_cards']):
        raise ReportConfigurationError('Invalid summary card')
    return layout


def _initialize_examples(home):
    root = home / '.pixiu' / 'report-templates'
    if root.parent.is_symlink() or root.is_symlink():
        raise ReportConfigurationError('User template directory must not be a symlink')
    if root.exists():
        return root
    source = ROOT / 'starter-review'
    files = {name: _read(source / name, limit) for name, limit in (
        ('template.json', 16 * 1024), ('index.html', 128 * 1024), ('style.css', 64 * 1024))}
    root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        prepared = Path(tmp) / 'templates'
        example = prepared / 'starter-review'
        example.mkdir(parents=True)
        for name, content in files.items():
            (example / name).write_text(content, encoding='utf-8')
        # A separate lock avoids replacing an existing, even empty, directory.
        lock = root.parent / '.report-templates-init'
        try:
            lock.mkdir()
        except FileExistsError:
            if not root.is_dir():
                raise ReportConfigurationError('Template initialization already in progress')
        else:
            try:
                if not root.exists() and not root.is_symlink():
                    prepared.rename(root)
                    print(f'Report template example: {root / "starter-review"}')
            finally:
                lock.rmdir()
    return root


def prepare_templates(template_id='review', template_dir=None, layout_path=None):
    if not _identifier(template_id):
        raise ReportConfigurationError('Invalid report template ID')
    themes = _themes()
    locales = _locales(Path.home() / '.pixiu' / 'report-locales')
    presets = {}
    for name in BUILTINS:
        try:
            preset = _layout(_load_json(ROOT / name / 'layout.json', 64 * 1024), {}, themes, locales, complete=True)
            if preset['template'] != name:
                raise ReportConfigurationError('Built-in layout ID mismatch')
            presets[name] = preset
        except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
            raise ReportConfigurationError(f'Invalid installed report layout: {name}') from exc
    if template_dir is None:
        try:
            user_root = _initialize_examples(Path.home())
        except (OSError, ValueError, RuntimeError) as exc:
            if template_id not in BUILTINS:
                raise ReportConfigurationError('User report template directory unavailable') from exc
            print('Warning: could not initialize the user report template directory.')
            user_root = None
    else:
        user_root = Path(template_dir).expanduser().resolve()
    directory = (ROOT if template_id in BUILTINS else user_root) / template_id
    if directory.is_symlink() or not directory.is_dir():
        raise ReportConfigurationError(f'Unknown report template: {template_id}')
    manifest = _load_json(directory / 'template.json', 16 * 1024)
    if (not isinstance(manifest, dict) or manifest.keys() != {'schema', 'id', 'name', 'layout_preset'} or
            manifest['schema'] != TEMPLATE_SCHEMA or manifest['id'] != template_id or
            manifest['layout_preset'] not in BUILTINS or not isinstance(manifest['name'], str) or
            not 1 <= len(manifest['name']) <= 128):
        raise ReportConfigurationError('Invalid report template manifest')
    parser = _TemplateHTML()
    parser.feed(_read(directory / 'index.html', 128 * 1024))
    body = parser.finish()
    style = directory / 'style.css'
    css = _template_css(_read(style, 64 * 1024)) if style.exists() or style.is_symlink() else ''
    initial = (_layout(_load_json(Path(layout_path).expanduser(), 64 * 1024), presets, themes, locales)
               if layout_path is not None else presets[manifest['layout_preset']])
    return {'id': template_id, 'body': body, 'css': css, 'presets': presets, 'initial': initial,
            'themes': themes, 'locales': locales}


def plan_report(output, names, template_id='review', template_dir=None, layout_path=None):
    run_id = uuid.uuid4().hex
    target = (Path('pxdata') / 'reports' / run_id if output is None else Path(output).expanduser()).absolute()
    if len(set(names)) != len(names):
        raise ReportConfigurationError('Report test names must be distinct')
    if len(names) > 1 and target.suffix.lower() == '.html':
        raise ReportConfigurationError('Multiple tests require a report directory, not an HTML file')
    templates = prepare_templates(template_id, template_dir, layout_path)
    index = None
    if target.suffix.lower() == '.html':
        paths = [target]
    else:
        if (target / 'index.html').exists() or (target / 'cases').exists():
            target = target / run_id
        if len(names) == 1:
            paths = [target / 'index.html']
        else:
            index = target / 'index.html'
            paths = [target / 'cases' / f'case-{i + 1:03d}.html' for i in range(len(names))]
    cases = {name: {'path': str(path), 'run_id': run_id, 'case_id': f'case-{i + 1:03d}', 'template': templates,
                    'replace': target.suffix.lower() == '.html'}
             for i, (name, path) in enumerate(zip(names, paths))}
    return cases, index


def _write(path, chunks, replace=True):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            for chunk in chunks:
                stream.write(chunk)
        if replace:
            os.replace(temporary, path)
        else:
            os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    return str(path)


def _head(title, css, nonce, interactive=False, language='en'):
    csp = (f"default-src 'none'; style-src 'nonce-{nonce}'; base-uri 'none'; form-action 'none'; "
           + (f"script-src 'nonce-{nonce}'" if interactive else "script-src 'none'"))
    return (f'<!doctype html><html lang="{html.escape(language, quote=True)}"><head><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{csp}">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{html.escape(title)}</title><style nonce="{nonce}">{css}</style></head>')


def write_backtest_report(report, template, path, replace=True):
    nonce = secrets.token_hex(16)
    css = _read(ROOT / 'viewer.css', 64 * 1024) + '\n' + template['css']
    js = _read(ROOT / 'viewer.js', 128 * 1024)
    title = f"Pixiu Backtest Report: {report['run']['name']}"
    bootstrap = {key: template[key] for key in ('presets', 'initial', 'themes', 'locales')}

    def chunks():
        yield _head(title, css, nonce, interactive=True, language=template['initial']['language'])
        yield f'<body data-pixiu-template="{template["id"]}">{template["body"]}'
        yield '<script id="pixiu-report-layouts" type="application/json">'
        yield _safe_script_json(bootstrap)
        yield '</script><script id="pixiu-backtest-data" type="application/json">'
        yield from json_chunks(report)
        yield f'</script><script nonce="{nonce}">{js}</script></body></html>'

    return _write(path, chunks(), replace=replace)


def write_comparison(path, rows):
    keys = [('total_net_profit', 'Native net profit (price P/L)'), ('total_net_profit_rate', 'Native return'),
            ('max_drawdown', 'Max drawdown'), ('max_drawdown_rate', 'Drawdown rate'),
            ('sharpe_ratio', 'Sharpe'), ('sortino_ratio', 'Sortino'), ('total_trades', 'Total trades'),
            ('min_volume', 'Min lots'), ('max_volume', 'Max lots')]
    cols = ['Test', 'Run status', 'Report', 'Symbol', 'Currency', 'Executed UTC window', 'Cost model']
    cols += [label for _, label in keys] + ['Final liquidation net', 'Net excluding final liquidation']
    content = ['<body><main class="px-panel"><h1>Pixiu Backtest Comparison</h1>',
               '<p>Compare amounts only across compatible currencies, periods and cost models.</p><div class="px-scroll"><table><thead><tr>']
    content.extend(f'<th scope="col">{label}</th>' for label in cols)
    content.append('</tr></thead><tbody>')
    for row in rows:
        label = html.escape(row['name'])
        if row.get('path'):
            href = Path(row['path']).relative_to(Path(path).parent).as_posix()
            label = f'<a href="{html.escape(href, quote=True)}">{label}</a>'
        cells = [row.get('execution_status', 'failed'), row['status'], row.get('symbol'), row.get('currency'), row.get('window')]
        cost = row.get('cost_model')
        cells.append(f"Spread {cost['spread_points']} pts / commission {cost['configured_commission']}" if cost else None)
        for key, _ in keys:
            metric = row.get('metrics', {}).get(key, {})
            value = metric.get('value')
            if isinstance(value, (int, float)):
                precision = metric.get('precision', 2)
                value = f'{value * 100:.{precision}f}%' if metric.get('type') == '%' else f'{value:.{precision}f}'
            cells.append(value)
        cells.extend(row.get('derived', {}).get(key, {}).get('value') for key in ('terminal_net', 'net_excluding_terminal'))
        content.append(f'<tr><th scope="row">{label}</th>' + ''.join(
            f'<td>{html.escape(str(value)) if value is not None else "Unavailable"}</td>' for value in cells) + '</tr>')
    content.append('</tbody></table></div></main></body></html>')
    return _write(path, [_head('Pixiu Backtest Comparison', _read(ROOT / 'viewer.css', 64 * 1024), secrets.token_hex(16)),
                         *content], replace=False)
