import unittest
from analysis import parse_csv, timestamp, aggregate, structure, open_gaps
from app import process
from markets import demo, FRAMES


class StructureTests(unittest.TestCase):
    def setUp(self):
        # A high at 12 and low at 7, then a wick, bullish break and bearish break.
        self.rows = [[i,c,h,l,c,1] for i,(h,l,c) in enumerate([
            (10,8,9),(12,9,11),(11,7,10),(13,8,11),(14,9,13),
            (15,10,14),(14,6,6.5)])]

    def test_breaks(self):
        swings,events,trend,sweeps=structure(self.rows,1)
        self.assertEqual([(e['i'],e['kind'],e['side']) for e in events],
                         [(4,'BOS',1),(6,'CHoCH',-1)])
        self.assertEqual(trend,-1)
        self.assertEqual([x['i'] for x in sweeps],[3])
        self.assertTrue(all(s['confirmed']==s['i']+1 for s in swings))

    def test_touch_is_not_break(self):
        self.rows[4][4]=12
        self.assertEqual(structure(self.rows[:5],1)[1],[])

    def test_historical_breaks_do_not_change(self):
        rows=demo('BTC',14400)
        events=structure(rows,3)[1]
        for i in range(20,len(rows),19):
            self.assertEqual(structure(rows[:i],3)[1],[e for e in events if e['i']<i])

    def test_gap_fill(self):
        rows=[[0,1,2,1,2,1],[1,2,5,1,5,1],[2,5,6,4,6,1],[3,6,7,3,4,1]]
        self.assertEqual(open_gaps(rows),[dict(i=2,low=2,high=3,side=1)])
        self.assertFalse(open_gaps(rows+[[4,4,5,1,2,1]]))

    def test_flat(self):
        rows='time,open,high,low,close\n'+'\n'.join(f'{1700000000+i},1,1,1,1' for i in range(20))
        result=process(dict(source='csv',csv=rows))
        self.assertEqual(result['trend'],0)
        self.assertIsNone(result['support'])
        self.assertIsNone(result['resistance'])

    def test_demo(self):
        for symbol in ('BTC','ETH','SOL'):
            for interval in FRAMES:
                response=process(dict(source='demo',interval=interval,symbol=symbol))
                self.assertGreaterEqual(len(response['rows']),100)


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.csv='Time,Open,High,Low,Close,Volume\n'+'\n'.join(
            f'2025-01-01T{i:02d}:00:00Z,2,4,1,3,12' for i in reversed(range(24)))

    def test_import(self):
        rows=parse_csv(self.csv.encode())
        self.assertEqual(rows[0][0],1735689600)
        self.assertEqual(aggregate(rows,14400,3600)[0],[1735689600,2,4,1,3,48])
        self.assertEqual(timestamp('2025-01-01T02:00:00+02:00'),timestamp('1735689600000'))

    def test_errors(self):
        for bad in ['','date,time',self.csv.replace(',4,',',1,'),self.csv.replace(',3,',',nan,'),
                    self.csv.replace('T05','T06'),self.csv.replace('T05','T77')]:
            with self.assertRaises(ValueError):
                parse_csv(bad.encode())


if __name__=='__main__':
    unittest.main()
