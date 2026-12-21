"""Offline practice series and optional public market snapshots."""
import math
import random
import json
import time
from urllib.request import Request, urlopen
from analysis import aggregate

SYMBOLS = {'BTC': 1, 'ETH': .034, 'SOL': .00158}
FRAMES = [900,3600,14400,86400]


def demo(symbol, interval):
    rng = random.Random(74 + list(SYMBOLS).index(symbol))
    # A seeded example with several reversals, sampled every 15 minutes.
    anchors = [90800,92400,97200,95000,96800,93200,94600,92500,94000,91800,
               93200,91800,92600,90600,91800,89900,91300,88900,90600,89450,
               91700,91100,93500,92500,94500,93400,95100,93950,96600,94000,95500]
    start = 1735689600
    price = 89600
    rows = []
    length = (len(anchors)-1)*80
    for i in range(96*100):
        j = i-96*100+length
        if j >= 0:
            k, frac = divmod(j,80)
            target = anchors[k] + (anchors[k+1]-anchors[k])*frac/80
        else:
            target = 92400+3500*math.sin(i/436)+1450*math.cos(i/125)
        old = price
        price += (target-price)*.079 + rng.gauss(0,93)
        h,l = max(price,old)+rng.random()*90,min(price,old)-rng.random()*90
        rows.append([start+i*900,*[round(x*SYMBOLS[symbol], 2) for x in (old,h,l,price)],
                     round((rng.expovariate(.04)+abs(old-price)*.24)*(.6+math.sin(i/23)**2),3)])
    return aggregate(rows,interval,900)[-350:]


def market(symbol, interval):
    g = 3600 if interval == 14400 else interval
    url = f'https://api.exchange.coinbase.com/products/{symbol}-USD/candles?granularity={g}'
    req = Request(url,headers={'User-Agent':'Strata/1.0'})
    with urlopen(req,timeout=10) as response:
        data = json.load(response)
    now = time.time()
    rows = sorted([int(t),float(o),float(h),float(l),float(c),float(v)]
                  for t,l,h,o,c,v in data if t+g <= now)
    rows = aggregate(rows,interval,g,True)
    if len(rows)<20:
        raise ValueError('Too few candles returned.')
    return rows
