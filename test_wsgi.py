import io
import json
import unittest
from wsgi import application

class WsgiTests(unittest.TestCase):
    def request(self, path, method='GET', payload=None):
        body = json.dumps(payload).encode() if payload is not None else b''
        status = []
        chunks = application({'PATH_INFO': path, 'REQUEST_METHOD': method,
                              'CONTENT_TYPE': 'application/json',
                              'CONTENT_LENGTH': str(len(body)),
                              'wsgi.input': io.BytesIO(body)},
                             lambda s, h: status.append(s))
        return status[0], b''.join(chunks)

    def test_index(self):
        status, body = self.request('/')
        self.assertEqual(status, '200 OK')
        self.assertIn(b'Strata', body)

    def test_analysis(self):
        status, body = self.request('/analyze', 'POST',
             {'source':'demo','symbol':'BTC','interval':14400,'width':3})
        self.assertEqual(status, '200 OK')
        self.assertGreater(len(json.loads(body)['rows']), 20)

    def test_invalid(self):
        self.assertEqual(self.request('/analyze','POST',{'width':0})[0],
                         '400 Bad Request')
