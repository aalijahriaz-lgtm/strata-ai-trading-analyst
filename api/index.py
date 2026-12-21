"""Request-driven Python entrypoint for the free Vercel deployment."""
from datetime import datetime
import json
from pathlib import Path
import time
from urllib.parse import parse_qs
from zipfile import Path as ZipPath, ZipFile

import feeds
import wsgi

# Read static assets and saved data directly from the source bundle.
archive = Path(__file__).resolve().parent.parent / 'Strata-GitHub-Netlify-Ready.zip'
if archive.is_file():
    project_files = ZipPath(ZipFile(archive), 'Strata/')
    feeds.ROOT = project_files
    wsgi.ROOT = project_files


def application(environ, start_response):
    params = parse_qs(environ.get('QUERY_STRING', ''))
    path = params.get('__strata_path', [environ.get('PATH_INFO', '/')])[0]
    environ = dict(environ, PATH_INFO=path)
    if path == '/gold' and environ.get('REQUEST_METHOD') == 'GET':
        # A serverless request samples on demand, without a background thread.
        now = int(time.time())
        result = {'samples': [], 'checked': 0, 'now': now}
        try:
            quote = feeds.spot_quote()
            timestamp = int(datetime.fromisoformat(quote['updatedAt'].replace('Z', '+00:00')).timestamp())
            price = float(quote['price'])
            if 0 < price < 1e8 and -5 <= now - timestamp <= 75:
                result['samples'] = [[timestamp, price]]
                result['checked'] = now
        except (ValueError, KeyError, TypeError, OSError, OverflowError):
            pass
        body = json.dumps(result).encode()
        start_response('200 OK', [('Content-Type', 'application/json'), ('Cache-Control', 'no-store'), ('Content-Length', str(len(body)))])
        return [body]
    return wsgi.application(environ, start_response)


app = application
