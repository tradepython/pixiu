"""Lossless column projection for the standalone HTML transport."""

import json
import math
from itertools import islice


COLUMNS_SCHEMA = 'pixiu-report-columns-v1'
FRAME_FIELDS = ('time', 'open', 'high', 'low', 'close', 'volume')
ACCOUNT_VALUES = ('balance', 'equity', 'margin', 'profit', 'free_margin')


class Column:
    def __init__(self, length, source):
        self.length = length
        self.source = source

    def __iter__(self):
        return iter(self.source)


def column(values):
    return Column(len(values), values)


def json_value(value):
    if not isinstance(value, (float, int, str)) and value is not None:
        value = value.item()
    if isinstance(value, float):
        if not math.isfinite(value):
            return None
        if value.is_integer() and abs(value) < 2**53 and (value != 0 or math.copysign(1, value) > 0):
            return int(value)
    return value


def _dumps(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':')).replace('<', '\\u003c')


def json_chunks(value):
    """Use the C encoder in bounded batches, including for strided feed views."""
    if isinstance(value, Column):
        yield '['
        stream = iter(value)
        separator = ''
        count = 0
        while True:
            batch = list(map(json_value, islice(stream, 4096)))
            if not batch:
                break
            count += len(batch)
            yield separator + _dumps(batch)[1:-1]
            separator = ','
        if count != value.length:
            raise ValueError('Invalid offline report column length')
        yield ']'
    elif isinstance(value, dict):
        yield '{'
        for index, (key, item) in enumerate(value.items()):
            if index:
                yield ','
            yield _dumps(key) + ':'
            yield from json_chunks(item)
        yield '}'
    elif isinstance(value, list):
        yield '['
        if value and isinstance(value[0], Column):
            for index, item in enumerate(value):
                if index:
                    yield ','
                yield from json_chunks(item)
        else:
            for index in range(0, len(value), 256):
                yield (',' if index else '') + _dumps(value[index:index + 256])[1:-1]
        yield ']'
    else:
        yield _dumps(value)


def decode_chart(report):
    """Rebuild the normal chart-protocol projection from a parsed HTML payload."""
    chart = report['chart']
    packed = report.get('chart_columns')
    if packed is None:
        return chart
    if packed['version'] != COLUMNS_SCHEMA:
        raise ValueError('Unsupported offline report encoding')

    def rows(columns):
        return (dict(zip(columns, row)) for row in zip(*columns.values()))

    phases = packed['phases']
    frames = [{'type': 'bar', 'symbol': report['run']['symbol'], 'timeframe': report['run']['feed_timeframe'], **row}
              for row in rows(packed['frames'])]
    account = [{**row, 'phase': phases[row['phase']]} for row in rows(packed['account'])]
    axes = packed['times']
    series = []
    for definition in chart['series']:
        data = packed['series'][definition['id']]
        columns = {'time': axes[data['time']], 'available_time': axes[data['available_time']], 'value': data['value']}
        series.append({**definition, 'data': list(rows(columns))})
    orders = [{'uid': event['order_uid'], 'symbol': event['symbol'], 'side': event['side'], 'time': event['time'],
               'event': event['effect'].upper() if event['type'] == 'fill' else event['type'].upper(),
               'price': float(event['price']) if event.get('price') is not None else None,
               'volume': float(event['volume']) if event.get('volume') is not None else None}
              for event in report['executions'] if event['type'] != 'continuation']
    return {**chart, 'frames': frames, 'account': account, 'series': series, 'orders': orders}
