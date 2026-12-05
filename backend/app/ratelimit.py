"""Small in-memory sliding-window rate limiter.

Per-process only: with several gunicorn workers each worker keeps its own counters,
so the effective limit is multiplied. For a larger deployment put a shared store
(Redis) or an API gateway in front. This still stops casual password guessing.
"""
import threading
import time

from flask import current_app, request

_hits = {}
_lock = threading.Lock()


def enabled():
    cfg = current_app.config
    return not (cfg.get("TESTING") and not cfg.get("RATELIMIT_IN_TESTS"))


def hit(key, limit, window):
    """Record an attempt. Returns (allowed, seconds_until_retry)."""
    if not enabled():
        return True, 0
    now = time.time()
    with _lock:
        recent = [t for t in _hits.get(key, []) if now - t < window]
        if len(recent) >= limit:
            _hits[key] = recent
            return False, int(window - (now - recent[0])) + 1
        recent.append(now)
        _hits[key] = recent
    return True, 0


def client_ip():
    return request.remote_addr or "unknown"


def reset():
    with _lock:
        _hits.clear()
