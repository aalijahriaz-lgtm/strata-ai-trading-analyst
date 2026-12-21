"""Read-only indicative market history. Snapshot timestamps are candle opens."""
import json
import math
import time
import re
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from analysis import aggregate

ROOT = Path(__file__).parent
LIST = json.loads((ROOT/'instruments.json').read_text())
TICKERS = [s for name,s,tv,category in LIST if s]
PERIODS = {60:('1m','1d'),300:('5m','5d'),900:('15m','5d'),3600:('1h','1mo'),14400:('1h','1mo'),86400:('1d','1y')}
_cache = {}


def valid_symbol(symbol):
    return isinstance(symbol,str) and bool(re.fullmatch(r'[A-Z0-9^][A-Z0-9.=_^-]{0,23}',symbol))


def history(symbol, interval):
    if not valid_symbol(symbol) or interval not in PERIODS:
        raise ValueError('Unknown instrument or timeframe.')
    key = (symbol, interval)
    if key in _cache and time.time()-_cache[key]['checked']<55:
        return _cache[key]
    unit, period = PERIODS[interval]
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?interval={unit}&range={period}'
    req = Request(url, headers={'User-Agent':'Mozilla/5.0 (compatible; Strata personal chart viewer)'})
    with urlopen(req, timeout=8) as res:
        result = json.load(res)['chart']['result'][0]
    q = result['indicators']['quote'][0]
    now = int(time.time())
    rows = []
    for i,t in enumerate(result['timestamp']):
        if not t or t + (3600 if interval==14400 else interval) > now:
            continue
        o,h,l,c = (q[k][i] for k in ('open','high','low','close'))
        v = q['volume'][i] or 0 if q.get('volume') else 0
        if not all(a and math.isfinite(a) and a>0 for a in (o,h,l,c)):
            continue
        if l<=min(o,c)<=max(o,c)<=h:
            rows.append([t,o,h,l,c,v])
    if interval==14400:
        rows=[r for r in aggregate(rows,interval,3600) if r[0]+interval<=now]
    if len(rows)<20:
        raise ValueError('No usable data.')
    data = dict(rows=rows[-500:],checked=now)
    if len(_cache)>=80:
        _cache.pop(next(iter(_cache)))
    _cache[key] = data
    return data


def get_history(symbol, interval):
    if not valid_symbol(symbol) or interval not in PERIODS:
        raise ValueError('Unknown instrument or timeframe.')
    try:
        return history(symbol,interval)
    except Exception:
        cached = _cache.get((symbol,interval))
        path=ROOT/'snapshots'/f'{TICKERS.index(symbol) if symbol in TICKERS else -1}-{interval}.json'
        if cached is None and path.exists():
            cached=json.loads(path.read_text())
        if cached:
            return dict(**cached,offline=True)
        raise ValueError('Feed unavailable. Try TradingView, a different timeframe or a CSV.') from None


def spot_quote():
    """An indicative spot quote, never mixed into the futures candles."""
    cached = _cache.get('gold')
    if cached and time.time()-cached['checked']<15:
        return cached
    with urlopen(Request('https://api.gold-api.com/price/XAU',
                         headers={'User-Agent':'Strata/2.0'}),timeout=5) as res:
        value = json.load(res)
    if value['symbol']!='XAU' or value['currency']!='USD' or not 0<value['price']<1e8:
        raise ValueError('Invalid quote')
    _cache['gold']=dict(price=value['price'],updatedAt=value['updatedAt'],checked=time.time())
    return _cache['gold']
