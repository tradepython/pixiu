"""Capture offline-only facts without changing tester accounting or live messages."""

import math
from array import array
from decimal import Decimal
from functools import wraps

import pixiu

from .backtest_report import SCHEMA
from .protocol import CHART_PROTOCOL_VERSION, LegacyChartAdapter
from .report_columns import ACCOUNT_VALUES, COLUMNS_SCHEMA, FRAME_FIELDS, Column, column


def _number(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _amount(value, digits):
    number = _number(value)
    return None if number is None else f'{number:.{digits}f}'


def _capture_only(method):
    @wraps(method)
    def guarded(self, *args, **kwargs):
        if self.error is None:
            try:
                method(self, *args, **kwargs)
            except Exception as exc:
                self.error = (method.__name__, type(exc).__name__)
    return guarded


class ReportCapture:
    def __init__(self):
        self.phase = 'initial'
        self.reason = None
        self.first = self.last = None
        self.frames = {key: array('d') for key in FRAME_FIELDS}
        self.account_time = array('d')
        self.drawdown = array('d')
        self.drawdown_rate = array('d')
        self.account_phase = array('B')
        self.phases = []
        self.events = []
        self.error = None

    @_capture_only
    def market(self, tester):
        i = tester.context.tick_current_index
        if self.first is None:
            self.first = i
        self.last = i
        if tester.scenario_engine.enabled:
            row = tester.tick_info[i]
            for key, field in zip(FRAME_FIELDS, ('t', 'o', 'h', 'l', 'c', 'v')):
                self.frames[key].append(row[field])

    @_capture_only
    def account(self, tester, point, time):
        temp = tester.context.temp
        self.account_time.append(time)
        self.drawdown.append(temp['max_drawdown'])
        self.drawdown_rate.append(temp['max_drawdown_rate'])
        if self.phase not in self.phases:
            self.phases.append(self.phase)
        self.account_phase.append(self.phases.index(self.phase))

    @_capture_only
    def order(self, tester, kind, order, effect=None, before=None):
        ctx = tester.context
        precision = ctx.default_digits
        current = _number(tester.current_time())
        event = {'type': kind, 'event_seq': len(self.events) + 1, 'time': current,
                 'phase': self.phase, 'order_uid': str(order['uid']), 'symbol': str(order['symbol']),
                 'side': 'BUY' if str(order['cmd']).upper().startswith('BUY') else 'SELL'}
        if kind in ('fill', 'seed_position', 'pending_create', 'continuation'):
            event.update(volume=_amount(order['volume'], ctx.volume_precision), volume_unit='lot',
                         volume_precision=ctx.volume_precision)
            if kind != 'continuation':
                price = _number(order['close_price' if effect == 'close' else 'open_price'])
                exact_price = Decimal(str(price)) if price is not None else None
                price_digits = max(ctx.price_digits, -exact_price.as_tuple().exponent) if exact_price is not None else ctx.price_digits
                event.update(price=format(exact_price, f'.{price_digits}f') if exact_price is not None else None,
                             price_precision=price_digits)
        if kind == 'continuation' and order.get('from_uid') is not None:
            event['from_uid'] = str(order['from_uid'])
        if kind == 'modify':
            event['before'] = {key: _number(before.get(key)) for key in ('stop_loss', 'take_profit', 'open_price')}
            event['after'] = {key: _number(order.get(key)) for key in event['before']}
        if kind == 'fill':
            event.update(effect=effect, fill_id=f'fill-{event["event_seq"]}')
        if effect == 'close':
            known_zero = not tester.scenario_engine.enabled and ctx.commission == 0
            profit = _amount(order['profit'], precision)
            zero = _amount(0, precision) if known_zero else None
            event.update(reason=self.reason or ('strategy_exit' if self.phase == 'ea' else 'unknown'),
                         pnl={'currency': ctx.account['currency'], 'precision': precision, 'trade_profit': profit,
                              'commission_cost': zero, 'swap_cash_effect': zero,
                              'other_cost': zero, 'net': profit if known_zero else None,
                              'coverage': 'complete' if known_zero else 'partial'})
        self.events.append(event)

    def build(self, tester, case, name):
        if self.error is not None:
            action, error_type = self.error
            raise ValueError(f'Offline data capture failed during {action} ({error_type})')
        ctx = tester.context
        frames = self.frames
        symbol = tester.symbol
        timeframe = tester.tick_timeframe
        if not tester.scenario_engine.enabled and self.first is not None:
            rows = tester.tick_info[self.first:self.last + 1]
            frames = {key: rows[field] for key, field in zip(FRAME_FIELDS, ('t', 'o', 'h', 'l', 'c', 'v'))}
        count = len(frames['time'])
        source = 'scenario_effective' if tester.scenario_engine.enabled else 'native'
        window = {'first_time': _number(frames['time'][0]), 'last_time': _number(frames['time'][-1])} if count else None
        accounts = ctx.account_logs
        if len(accounts) != len(self.account_time):
            raise ValueError('Offline account capture does not match the engine snapshots')
        account_columns = {key: Column(len(accounts), _AccountField(accounts, key)) for key in ACCOUNT_VALUES}
        account_columns.update(time=column(self.account_time), drawdown=column(self.drawdown),
                               drawdown_rate=column(self.drawdown_rate), phase=column(self.account_phase))
        native = {key: {**{attr: item[attr] for attr in ('desc', 'type', 'precision') if attr in item},
                        'value': item['value'] if isinstance(item['value'], (str, int)) else _number(item['value'])}
                  for key, item in ctx.report.items()}
        adapter = LegacyChartAdapter(script_settings=ctx.script_settings, default_symbol=symbol)
        # Legacy Plot data is projected, not copied wholesale into the public report.
        panes, definitions = adapter._build_panes_and_series()
        points, series_columns = {}, {}
        for plot in ctx.ctx.get('charts_data', []):
            if not isinstance(plot.get('data'), dict):
                continue
            pane = adapter._safe_id(plot.get('cn') or 'default')
            time = _number(plot.get('time'))
            if time is None:
                continue
            for key, value in plot['data'].items():
                series_id = adapter._series_id(pane, key)
                if isinstance(value, dict):
                    point_time = _number(value.get('time', time))
                    value = value.get('value')
                else:
                    point_time = time
                number = _number(value)
                if point_time is not None and number is not None:
                    if series_id not in points:
                        points[series_id] = {'id': series_id, 'pane': definitions.get(series_id, {}).get('pane', pane),
                                             'name': str(key), 'symbol': symbol, 'type': 'line', 'data': [],
                                             'source': {'type': 'ea_plot'}}
                        series_columns[series_id] = _PlotColumns()
                    series_columns[series_id].append(point_time, time, number)
        times = []
        encoded_series = {key: series.encode(times) for key, series in series_columns.items()}
        pane_projection = [{key: pane[key] for key in ('id', 'type', 'title') if isinstance(pane.get(key), str)} for pane in panes]
        for pane_id in sorted({series['pane'] for series in points.values()} - {pane['id'] for pane in pane_projection}):
            pane_projection.append({'id': pane_id, 'type': 'indicator', 'title': pane_id})

        liquidation = ctx.ctx.get('liquidation')
        errid, _ = ctx.get_error()
        status = 'complete' if not errid and liquidation and liquidation.get('success') else ('partial' if count or self.events else 'failed')
        remaining = [{key: order[key] for key in ('uid', 'symbol', 'volume')}
                     for order in (liquidation or {}).get('remaining_orders', [])]
        terminal = [event for event in self.events if event.get('reason') == 'test_end_liquidation' and event.get('effect') == 'close']
        costs_known = not tester.scenario_engine.enabled and ctx.commission == 0
        derived = {'terminal_fill_count': {'value': len(terminal), 'status': 'available' if liquidation else 'partial'},
                   'terminal_net': {'value': None, 'status': 'unavailable', 'reason': 'COST_BASIS_UNVERIFIED'},
                   'net_excluding_terminal': {'value': None, 'status': 'unavailable', 'reason': 'COST_BASIS_UNVERIFIED'}}
        if costs_known and status == 'complete' and native['total_net_profit']['value'] is not None and all(
                event['pnl']['net'] is not None for event in terminal):
            end_net = sum((Decimal(event['pnl']['net']) for event in terminal), Decimal(0))
            full = native['total_net_profit']['value']
            derived['terminal_net'] = {'value': f'{end_net:.{ctx.default_digits}f}', 'status': 'available'}
            derived['net_excluding_terminal'] = {'value': f'{Decimal(str(full)) - end_net:.{ctx.default_digits}f}', 'status': 'available'}

        roots, groups = {}, {}
        for event in self.events:
            uid = event['order_uid']
            roots[uid] = roots.get(event.get('from_uid'), uid) if event['type'] == 'continuation' else roots.get(uid, uid)
            if event.get('effect') == 'close':
                groups.setdefault(roots[uid], []).append(event['pnl']['net'])
        net_by_group = {uid: f'{sum(map(Decimal, values)):.{ctx.default_digits}f}'
                        for uid, values in groups.items() if all(value is not None for value in values)}
        return {'schema': SCHEMA,
                'run': {'name': name, 'run_id': case['run_id'], 'case_id': case['case_id'], 'symbol': symbol,
                        'currency': ctx.account['currency'], 'actual_window': window, 'feed_timeframe': timeframe,
                        'pixiu_version': pixiu.__version__,
                        'configured_window': {'start': str(ctx.start_time), 'end': str(ctx.end_time)},
                        'execution_status': status, 'errid': errid,
                        'cost_model': {'configured_commission': _number(ctx.commission),
                                       'spread_points': _number(ctx.spread_point),
                                       'dynamic_currency_conversion': tester.is_currency_conversion_enabled()}},
                'native_report': native, 'derived_report': derived,
                'chart': {'version': CHART_PROTOCOL_VERSION, 'mode': 'replay', 'metadata': {'offline_report': True},
                          'symbols': {symbol: {'symbol': symbol}}, 'panes': pane_projection, 'frames': [],
                          'indicators': [], 'series': list(points.values()), 'orders': [], 'positions': [], 'account': [],
                          'events': [], 'objects': [], 'assets': {}, 'logs': [], 'reports': {}},
                'chart_columns': {'version': COLUMNS_SCHEMA, 'frames': {key: column(values) for key, values in frames.items()},
                                  'account': account_columns, 'phases': self.phases, 'times': list(map(column, times)),
                                  'series': encoded_series},
                'market': {'datasets': [{'dataset_id': 'primary', 'symbol': symbol, 'source': source,
                                         'timeframe': timeframe, 'frame_count': count, 'time_semantics': 'engine_input',
                                         'view': 'matching'}] if count else []},
                'executions': self.events, 'realized_net_by_group': net_by_group,
                'settlement': {'status': ('complete' if liquidation['success'] else 'failed') if liquidation else 'unavailable',
                               'remaining_positions': remaining,
                               'terminal_fill_ids': [event['fill_id'] for event in terminal]},
                'coverage': {'market': 'complete' if count else 'unavailable',
                             'account': 'complete' if accounts else 'unavailable',
                             'executions': 'complete' if status == 'complete' else 'partial',
                             'costs': 'complete' if costs_known else 'partial'},
                'drawdown_peak_trough': {key: _number(ctx.temp.get(key)) for key in
                                         ('max_drawdown_peak_time', 'max_drawdown_trough_time',
                                          'max_drawdown_peak_equity', 'max_drawdown_trough_equity')}}


class _AccountField:
    def __init__(self, rows, key):
        self.rows = rows
        self.key = key

    def __iter__(self):
        return (row[self.key] for row in self.rows)


class _PlotColumns:
    def __init__(self):
        self.time = array('d')
        self.available = None
        self.values = array('d')
        self.sorted = True

    def append(self, time, available, value):
        if self.available is None and time != available:
            self.available = array('d', self.time)
        if self.available is not None:
            self.available.append(available)
        if self.time and time < self.time[-1]:
            self.sorted = False
        self.time.append(time)
        self.values.append(value)

    def encode(self, times):
        def intern(values):
            for index, existing in enumerate(times):
                if existing == values:
                    return index
            times.append(values)
            return len(times) - 1

        time, available, values = self.time, self.available, self.values
        if not self.sorted:
            order = sorted(range(len(time)), key=time.__getitem__)
            time = array('d', (time[i] for i in order))
            values = array('d', (values[i] for i in order))
            if available is not None:
                available = array('d', (available[i] for i in order))
        ref = intern(time)
        return {'time': ref, 'available_time': ref if available is None else intern(available), 'value': column(values)}
