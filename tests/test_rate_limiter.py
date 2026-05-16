import time

from src.ai.rate_limiter import RateLimiter


def test_allows_under_limit():
    rl = RateLimiter(max_per_minute=3)
    assert rl.check(1) is True
    assert rl.check(1) is True
    assert rl.check(1) is True


def test_blocks_over_limit():
    rl = RateLimiter(max_per_minute=3)
    rl.check(1)
    rl.check(1)
    rl.check(1)
    assert rl.check(1) is False


def test_independent_per_user():
    rl = RateLimiter(max_per_minute=2)
    rl.check(1)
    rl.check(1)
    assert rl.check(1) is False
    assert rl.check(2) is True
    assert rl.check(2) is True
    assert rl.check(2) is False


def test_window_expires():
    rl = RateLimiter(max_per_minute=2, window_seconds=0.1)
    rl.check(1)
    rl.check(1)
    assert rl.check(1) is False
    time.sleep(0.15)
    assert rl.check(1) is True
