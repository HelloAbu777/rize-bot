import time
from collections import defaultdict, deque


class RateLimiter:
    """In-memory per-user rate limiter using sliding window."""

    def __init__(self, max_per_minute: int, window_seconds: float = 60.0):
        self.max_per_minute = max_per_minute
        self.window_seconds = window_seconds
        self._hits: dict[int, deque[float]] = defaultdict(deque)

    def check(self, user_id: int) -> bool:
        """Return True if user is within limit, False if blocked.

        Records the hit if allowed.
        """
        now = time.monotonic()
        hits = self._hits[user_id]
        while hits and hits[0] < now - self.window_seconds:
            hits.popleft()
        if len(hits) >= self.max_per_minute:
            return False
        hits.append(now)
        return True
