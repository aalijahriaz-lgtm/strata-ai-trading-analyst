"""Production WSGI entrypoint for the original Python analysis server."""
import json
from app import ROOT, ASSETS, process, spot_feed


def application(environ, start_response):
    method = environ.get('REQUEST_METHOD')
    path = environ.get('PATH_INFO', '/')

    def send(data, mime='application/json', status='200 OK'):
        if isinstance(data, dict):
            data = json.dumps(data, allow_nan=False).encode()
        start_response(status, [
            ('Content-Type', mime), ('Content-Length', str(len(data))),
            ('Cache-Control', 'no-store'), ('X-Content-Type-Options', 'nosniff')
        ])
        return [data]

    if method == 'POST' and path == '/analyze':
        try:
            if environ.get('CONTENT_TYPE', '').split(';')[0] != 'application/json':
                raise ValueError('Expected JSON.')
            size = int(environ.get('CONTENT_LENGTH') or 0)
            if not 0 < size <= 5_000_000:
                raise ValueError('File too large. Use a CSV under 5 MB.')
            return send(process(json.loads(environ['wsgi.input'].read(size))))
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
            return send({'error': str(exc) if type(exc) is ValueError else 'Invalid data.'},
                        status='400 Bad Request')
    if method != 'GET':
        return send({'error': 'Method not allowed.'}, status='405 Method Not Allowed')
    if path == '/gold':
        return send(spot_feed.snapshot())
    if path in ('/instruments.json', '/Strata-XAUUSD.pine'):
        mime = 'application/json' if path.endswith('.json') else 'text/plain; charset=utf-8'
        return send((ROOT / path.lstrip('/')).read_bytes(), mime)
    if path in ASSETS:
        filename, mime = ASSETS[path]
        return send((ROOT / 'web' / filename).read_bytes(), mime)
    return send({'error': 'Not found.'}, status='404 Not Found')
