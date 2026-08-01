import time

from core.services.cache import TTLCache


def test_cache_get_set():
    cache = TTLCache(ttl_seconds=60)
    assert cache.get("a") is None
    cache.set("a", {"x": 1})
    assert cache.get("a") == {"x": 1}


def test_cache_expiry():
    cache = TTLCache(ttl_seconds=0.05)
    cache.set("a", 1)
    time.sleep(0.1)
    assert cache.get("a") is None


def test_cache_capacity():
    cache = TTLCache(ttl_seconds=60, max_entries=3)
    for i in range(5):
        cache.set(f"k{i}", i)
    assert len(cache._store) <= 3


def test_cache_clear():
    cache = TTLCache(ttl_seconds=60)
    cache.set("a", 1)
    cache.clear()
    assert cache.get("a") is None
