import unittest
from app import process
from spotfeed import SpotFeed


class SpotTests(unittest.TestCase):
    def test_quote_age_and_replay(self):
        feed = SpotFeed()
        now = 1767268800
        quote = dict(updatedAt='2026-01-01T12:00:00Z',price=3000.0)
        self.assertFalse(feed.accept(quote,now+76))
        self.assertFalse(feed.accept(quote,now-6))
        self.assertTrue(feed.accept(quote,now+2))
        self.assertFalse(feed.accept(quote,now+3))
        self.assertEqual(list(feed.history),[(now,3000.0)])

    def test_short_history_is_not_actionable(self):
        for n in range(1,12):
            d = process(dict(source='samples',rows=[
                [i*60,3000+i,3001+i,2999+i,3000+i,0] for i in range(1,n+1)]))
            self.assertEqual(d['trades'],[])
            self.assertIsNone(d['plan'])

    def test_reject_missing_bar(self):
        with self.assertRaises(ValueError):
            process(dict(source='samples',rows=[[60,4,4,4,4,0],[180,5,5,5,5,0]]))

    def test_breakout_after_pivot(self):
        for direction in [1,-1]:
            changes=[1,3,5,6,4,2,3,4,5,2,1,9]
            rows=[[60*i,*([3000+v*direction]*4),0] for i,v in enumerate(changes,1)]
            d=process(dict(source='samples',rows=rows))
            self.assertTrue(d['plan']['confirmed'])
            self.assertEqual(d['plan']['side'],direction)
            self.assertEqual(d['plan']['entry'],3000+9*direction)
