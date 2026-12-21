"""Candle arrays contain UTC seconds, open, high, low, close, volume."""
import csv
import io
import math
import statistics
from strategy import breakout
from datetime import datetime, timezone


def timestamp(value):
    try:
        n = int(value)
        if 10_000_000 <= n <= 99_999_999:
            return int(datetime.strptime(value, '%Y%m%d').replace(tzinfo=timezone.utc).timestamp())
        if n >= 10**12:
            n //= 1000
    except ValueError:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        n = int((dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).timestamp())
    if not 0 <= n <= 253402300799:
        raise ValueError
    return n


def parse_csv(raw):
    text = raw.decode('utf-8-sig').strip()
    if not text:
        raise ValueError('The CSV is empty.')
    reader = csv.DictReader(io.StringIO(text), delimiter=max(',;\t', key=text.splitlines()[0].count))
    reader.fieldnames = [s.strip().lower().strip('<>') for s in reader.fieldnames]
    key = next((k for k in ('timestamp', 'datetime', 'date', 'time') if k in reader.fieldnames), None)
    if not key or not set('open high low close'.split()).issubset(reader.fieldnames):
        raise ValueError('Include time, open, high, low, close and optional volume headers.')
    rows = {}
    for i, row in enumerate(reader, 2):
        try:
            date = row[key].strip()
            if key == 'date' and row.get('time'):
                date = date.replace('.', '-') + ' ' + row['time'].strip()
            t = timestamp(date)
            o,h,l,c,v = [float(row.get(k) or ('0' if k == 'volume' else '')) for k in
                         ('open','high','low','close','volume')]
            if not all(map(math.isfinite, (o,h,l,c,v))) or not (0 < l <= min(o,c) <= max(o,c) <= h < 1e30 and 0 <= v < 1e40):
                raise ValueError
        except (TypeError, AttributeError, ValueError, OverflowError, OSError):
            raise ValueError(f'Check the time, positive OHLC range and volume on row {i}.') from None
        if t in rows:
            raise ValueError(f'Duplicate time on row {i}.')
        rows[t] = [t,o,h,l,c,v]
        if len(rows) > 20000:
            raise ValueError('Import up to 20,000 rows at once.')
    if len(rows) < 20:
        raise ValueError('Include at least 20 candles.')
    return sorted(rows.values())


def aggregate(rows, interval, base, complete=False):
    if interval == base:
        return rows
    groups = {}
    for r in rows:
        groups.setdefault(r[0] // interval * interval, []).append(r)
    return [[t, g[0][1], max(x[2] for x in g), min(x[3] for x in g),
             g[-1][4], sum(x[5] for x in g)] for t,g in groups.items()
            if not complete or len(g)*base == interval]


def open_gaps(rows):
    """Find three-candle imbalances that have not been fully filled by wicks."""
    gaps = []
    later_low, later_high = float('inf'), float('-inf')
    for i in range(len(rows)-1,1,-1):
        high,low = rows[i][2:4]
        prev_high,prev_low = rows[i-2][2:4]
        if low > prev_high and later_low > prev_high:
            gaps.append(dict(i=i,side=1,low=prev_high,high=min(low,later_low)))
        if high < prev_low and later_high < prev_low:
            gaps.append(dict(i=i,side=-1,low=max(high,later_high),high=prev_low))
        later_low = min(later_low,low)
        later_high = max(later_high,high)
    return gaps


def structure(rows, width):
    """A pivot becomes actionable only after width candles to its right."""
    swings, events = [], []
    active, previous = {}, {}
    trend = 0
    sweeps, swept = [], set()
    for i, row in enumerate(rows):
        p = i - width
        if p >= width:
            window = rows[p-width:i+1]
            for side,k in ((1,2),(-1,3)):
                price = rows[p][k]
                # Last point of a flat top or bottom wins.
                if (any(side*(r[k]-price)>0 for r in window[:width])
                        or any(side*(r[k]-price)>=0 for r in window[width+1:])):
                    continue
                label = 'H' if side == 1 else 'L'
                if side in previous:
                    label = ('H' if price > previous[side] else 'L' if price < previous[side] else 'E') + label
                swings.append(dict(i=p, confirmed=i, price=price, side=side, label=label))
                previous[side] = price
                active[side] = (p, price)
        for side, (origin, level) in list(active.items()):
            if (row[4]-level)*side > 0:
                kind = 'CHoCH' if trend == -side else 'BOS'
                events.append(dict(i=i, origin=origin, kind=kind, side=side, price=level))
                trend = side
                del active[side]
            elif ((row[2 if side==1 else 3]-level)*side > 0 and
                  (row[4]-level)*side < 0 and (origin,side) not in swept):
                sweeps.append(dict(i=i, origin=origin, side=side, price=level))
                swept.add((origin,side))
    return swings, events, trend, sweeps


def analyze(rows, width, *, pixels=False):
    swings, events, trend, sweeps = structure(rows,width)
    last = rows[-1][4]
    ranges = [max(r[2],prev[4])-min(r[3],prev[4]) for prev,r in zip(rows[-15:-1],rows[-14:])]
    atr = statistics.mean(ranges) if ranges else 0.0
    tolerance = max(atr*.35,last*1e-9)
    def recent(side):
        pivots = [s for s in swings if s['side']==side]
        for pivot in reversed(pivots):
            price = pivot['price']
            if (price-last)*side > 0:
                hits = sum(abs(s['price']-price)<=tolerance for s in pivots)
                return dict(price=price, hits=hits, i=pivot['i'])
        return None

    return dict(**breakout(rows,events,pixels=pixels), gaps=open_gaps(rows), sweeps=sweeps, rows=rows, events=events, swings=swings, trend=trend, atr=atr,
                support=recent(-1), resistance=recent(1), tolerance=tolerance)
