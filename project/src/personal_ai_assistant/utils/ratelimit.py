import time, threading
class RateLimiter:
    def __init__(self, max_calls:int, period:float):
        self.max_calls, self.period = max_calls, period
        self.lock = threading.Lock()
        self.calls = []
    def __enter__(self):
        with self.lock:
            now = time.time()
            self.calls = [t for t in self.calls if now - t < self.period]
            if len(self.calls) >= self.max_calls:
                sleep = self.period - (now - self.calls[0])
                if sleep > 0:
                    time.sleep(sleep)
            self.calls.append(time.time())
    def __exit__(self, *exc):
        return False
