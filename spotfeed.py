"""Share public XAU samples between tabs. Only run while the chart is in use."""
from collections import deque
from datetime import datetime
from threading import Lock, Thread
import time

from feeds import spot_quote


class SpotFeed:
    def __init__(self):
        self.lock = Lock()
        self.history = deque(maxlen=1500)
        self.worker = None
        self.last_request = 0
        self.last_good = 0

    def accept(self, quote, now):
        t = int(datetime.fromisoformat(quote['updatedAt'].replace('Z','+00:00')).timestamp())
        p = float(quote['price'])
        if not (0 < p < 1e8 and -5 <= now-t <= 75):
            return False
        with self.lock:
            if self.history and t <= self.history[-1][0]:
                return False
            self.history.append((t,p))
            self.last_good = now
        return True

    def run(self):
        while True:
            try:
                self.accept(spot_quote(), time.time())
            except (ValueError, KeyError, OSError, TypeError, OverflowError):
                pass  # The client can still request the public endpoint directly.
            time.sleep(20)
            with self.lock:
                if time.monotonic() - self.last_request > 180:
                    self.worker = None
                    return

    def snapshot(self):
        with self.lock:
            self.last_request = time.monotonic()
            if self.worker is None or not self.worker.is_alive():
                self.worker = Thread(target=self.run, daemon=True)
                self.worker.start()
            return dict(samples=list(self.history), checked=self.last_good,
                        now=int(time.time()))
