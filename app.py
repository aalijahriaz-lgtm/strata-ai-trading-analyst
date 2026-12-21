"""Strata, a dependency-free single-user chart workbench."""
import argparse
import json
import statistics
import webbrowser
from threading import Timer
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from screen import analyze_screen
from feeds import get_history, PERIODS
from spotfeed import SpotFeed

spot_feed=SpotFeed()
from analysis import analyze, parse_csv, aggregate
from markets import demo, market, SYMBOLS, FRAMES

ROOT = Path(__file__).resolve().parent
ASSETS = {'/':('index.html','text/html; charset=utf-8'), '/style.css':('style.css','text/css'),
          '/app.js':('app.js','text/javascript'), '/chart.js':('chart.js','text/javascript'),
          '/inter.woff2':('inter.woff2','font/woff2')}


for js in ('studio','detect','watch','plan','catalog','scale','gold'):
    ASSETS['/'+js+'.js']=(js+'.js','text/javascript')


def process(params):
    width = params.get('width',3)
    interval = params.get('interval')
    source = params.get('source')
    symbol = params.get('symbol')
    if type(width) is not int or not 1 <= width <= 20:
        raise ValueError('Use 1 to 20 candles on each side.')
    if source == 'samples':
        rows=params['rows']
        if not 1<=len(rows)<=500:
            raise ValueError('Waiting for spot prices.')
        for i,(t,o,h,l,c,v) in enumerate(rows):
            if not (type(t) is int and 0<t<10**11 and t%60==0 and
                    (not i or t==rows[i-1][0]+60) and 0<l<=o<=h<1e8 and l<=c<=h and v==0):
                raise ValueError('Invalid spot sample.')
        result=analyze(rows,width)
        if len(rows)<12:
            result.update(plan=None,trades=[])
        return dict(**result,frames=[60],interval=60)
    if source == 'image':
        return analyze_screen(params['bars'],params['height'],width)
    if source == 'finance':
        snapshot=get_history(symbol,interval)
        return dict(**analyze(snapshot['rows'],width),frames=list(PERIODS), interval=interval,
                    checked=snapshot['checked'],offline=snapshot.get('offline',False))
    if source == 'csv':
        rows = parse_csv(params['csv'].encode())
        base = int(statistics.median_low([b[0]-a[0] for a,b in zip(rows,rows[1:])]))
        frames = [base]+[i for i in FRAMES if i>base and i%base==0 and len(rows)*base>=20*i]
        interval = interval or base
        if interval not in frames:
            raise ValueError('Select an available timeframe.')
        rows = aggregate(rows,interval,base)
        if len(rows)<20:
            raise ValueError('Too few candles in this timeframe.')
    else:
        frames = FRAMES
        if source not in ('demo','market') or symbol not in SYMBOLS or interval not in frames:
            raise ValueError('Choose a supported data source, pair and timeframe.')
        if source == 'demo':
            rows = demo(symbol,interval)
        else:
            try:
                rows = market(symbol,interval)
            except Exception as exc:
                raise ValueError('Coinbase unavailable. Try again later or import a CSV.') from exc
    return dict(**analyze(rows,width),frames=frames,interval=interval)


class Handler(BaseHTTPRequestHandler):
    def send(self,data,mime='application/json',status=200):
        if isinstance(data,dict):
            data=json.dumps(data,allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        if mime=='application/zip':
            self.send_header('Content-Disposition','attachment; filename="Strata.zip"')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/download' and (ROOT/'Strata.zip').is_file():
            self.send((ROOT/'web'/'download.html').read_bytes(),'text/html; charset=utf-8')
        elif path=='/gold':
            self.send(spot_feed.snapshot())
        elif path=='/Strata-XAUUSD.pine':
            self.send((ROOT/'Strata-XAUUSD.pine').read_bytes(),'text/plain; charset=utf-8')
        elif path=='/instruments.json':
            self.send((ROOT/'instruments.json').read_bytes())
        elif path in ASSETS:
            name,mime=ASSETS[path]
            self.send((ROOT/'web'/name).read_bytes(),mime)
        elif path=='/Strata.zip' and (ROOT/'Strata.zip').is_file():
            self.send((ROOT/'Strata.zip').read_bytes(),'application/zip')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path!='/analyze' or self.headers.get_content_type()!='application/json':
            return self.send_error(400)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=6_000_000:
                raise ValueError('File too large. Use a CSV under 5 MB.')
            params=json.loads(self.rfile.read(size))
            result=process(params)
        except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as exc:
            return self.send({'error':str(exc) if type(exc) is ValueError else 'Invalid data.'},status=400)
        self.send(result)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--host',default='127.0.0.1')
    parser.add_argument('--port',type=int,default=3000)
    parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    with ThreadingHTTPServer((args.host,args.port),Handler) as server:
        url=f'http://127.0.0.1:{args.port}'
        print('Strata running at',url,flush=True)
        if args.open:
            Timer(.5,webbrowser.open,args=[url]).start()
        server.serve_forever()
