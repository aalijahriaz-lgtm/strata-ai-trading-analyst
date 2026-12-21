import unittest
from unittest.mock import patch
from app import process
from feeds import LIST, get_history
from markets import demo


class ScreenshotTests(unittest.TestCase):
    def test_reverse_pixel_scale(self):
        rows=demo('BTC',14400)[-100:]
        bars=[[i*9,*[round((102000-p)/20) for p in r[1:5]]] for i,r in enumerate(rows)]
        result=process(dict(source='image',bars=bars,height=1000,width=3))
        self.assertEqual(result['trend'],1)
        self.assertEqual(result['support']['i'],95)
        self.assertEqual(result['resistance']['i'],90)
        self.assertIn('CHoCH',[e['kind'] for e in result['events']])

    def test_reject_invalid(self):
        for bars in ([],[[i,2,4,9,8] for i in range(20)],[[1,4,2,8,4]]*20):
            with self.assertRaises(ValueError):
                process(dict(source='image',bars=bars,height=500))


class MarketTests(unittest.TestCase):
    def test_market_allowlist(self):
        self.assertGreaterEqual(len(LIST),40)
        with self.assertRaises(ValueError):
            get_history('unknown',3600)

    @patch('app.get_history')
    def test_snapshot_status(self,history):
        history.return_value={'rows':demo('BTC',3600),'offline':True,'checked':100}
        result=process(dict(source='finance',symbol='GC=F',interval=3600))
        self.assertEqual(result['interval'],3600)
        self.assertTrue(result['offline'])
