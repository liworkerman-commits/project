"""
Auto-loaded by Python if present on sys.path.
This installs a logging filter that redacts API keys in any messages (URLs, headers, etc.).
"""
import logging, re

# Patterns:
#  - key=XXXXX in URLs/query
#  - api_key=XXXXX in URLs/query
#  - Authorization: Bearer TOKEN
_KEY_PAT = re.compile(r'(?i)(\b(?:key|api_key)\s*=\s*)([^&\s]+)')
_AUTH_PAT = re.compile(r'(?i)(Authorization\s*:\s*Bearer\s+)([A-Za-z0-9._\-]+)')

def _sanitize_str(s: str) -> str:
    if not isinstance(s, str):
        return s
    s = _KEY_PAT.sub(lambda m: m.group(1) + (m.group(2)[:6] + '***' if len(m.group(2)) > 6 else '***'), s)
    s = _AUTH_PAT.sub(lambda m: m.group(1) + (m.group(2)[:6] + '***' if len(m.group(2)) > 6 else '***'), s)
    return s

class RedactFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            # Sanitize msg and args (tuple or dict)
            if isinstance(record.msg, str):
                record.msg = _sanitize_str(record.msg)
            if record.args:
                if isinstance(record.args, tuple):
                    record.args = tuple(_sanitize_str(a) if isinstance(a, str) else a for a in record.args)
                elif isinstance(record.args, dict):
                    record.args = {k: (_sanitize_str(v) if isinstance(v, str) else v) for k, v in record.args.items()}
        except Exception:
            # Be fail-safe: never break logging
            pass
        return True

_installed = False
try:
    root = logging.getLogger()
    root.addFilter(RedactFilter())
    for h in list(root.handlers):
        h.addFilter(RedactFilter())
    _installed = True
except Exception:
    # In some apps, handlers attach later; we still install on root logger
    try:
        logging.getLogger().addFilter(RedactFilter())
        _installed = True
    except Exception:
        _installed = False


# Auto-injected by audit: lightweight rate limiter for requests.post
import threading, time
from contextlib import contextmanager

class _LeakyBucket:
    def __init__(self, capacity=100, period=60.0):
        self.capacity = capacity
        self.period = period
        self.allowance = capacity
        self.last_check = time.monotonic()
        self.lock = threading.Lock()
    @contextmanager
    def acquire(self):
        with self.lock:
            now = time.monotonic()
            elapsed = now - self.last_check
            self.last_check = now
            self.allowance = min(self.capacity, self.allowance + elapsed * (self.capacity / self.period))
            while self.allowance < 1.0:
                need = (1.0 - self.allowance) / (self.capacity / self.period)
                time.sleep(min(0.05, need))
                now2 = time.monotonic()
                elapsed2 = now2 - self.last_check
                self.last_check = now2
                self.allowance = min(self.capacity, self.allowance + elapsed2 * (self.capacity / self.period))
            self.allowance -= 1.0
        yield

try:
    import requests
    _bucket = _LeakyBucket(capacity=100, period=60.0)
    _orig_post = requests.post
    def _rl_post(*args, **kwargs):
        with _bucket.acquire():
            return _orig_post(*args, **kwargs)
    requests.post = _rl_post
except Exception:
    # Best-effort; do not crash the app
    pass
