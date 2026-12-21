import unittest
from strategy import breakout
from analysis import analyze
from app import process
from markets import demo


class StrategyTests(unittest.TestCase):
    def test_trigger_sides_and_levels(self):
        for side in [1,-1]:
            rows=[[i,100,101,99,100,0] for i in range(24)]
            rows.append([24,100,105,95,100+4*side,0])
            p=breakout(rows,[dict(i=14,side=side)])['plan']
            self.assertTrue(p['confirmed'])
            self.assertEqual(p['entry'],100+4*side)
            self.assertLess(side*(p['stop']-p['entry']),0)
            self.assertAlmostEqual(p['target']-p['entry'],2*(p['entry']-p['stop']))

    def test_wait_on_wick_or_missing_structure(self):
        rows=[[i,100,101,99,100,0] for i in range(24)]
        rows.append([24,100,108,99,101,0])
        p=breakout(rows,[dict(i=14,side=1)])['plan']
        self.assertFalse(p['confirmed'])
        self.assertEqual(p['entry'],108)
        rows[-1][4]=108
        self.assertFalse(breakout(rows,[])['plan']['confirmed'])

    def test_prior_signals_stable(self):
        r=demo('BTC',14400)
        trades=analyze(r,3)['trades']
        self.assertTrue(trades)
        for i in range(30,len(r),29):
            self.assertEqual(analyze(r[:i],3)['trades'],[t for t in trades if t['i']<i])

    def test_samples(self):
        rows=[[i*60,100,101,99,100,0] for i in range(1,13)]
        response=process(dict(source='samples',rows=rows))
        self.assertEqual(response['interval'],60)
        rows[-1][0]+=120
        with self.assertRaises(ValueError):
            process(dict(source='samples',rows=rows))
