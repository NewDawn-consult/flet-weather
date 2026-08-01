import threading
import time


class TTLCache:
    """Simple in-memory cache with per-entry expiry and a size cap."""

    def __init__(self, ttl_seconds: int = 300, max_entries: int = 256) -> None:
        self._ttl = ttl_seconds
        self._max = max_entries
        self._store: dict[str, tuple[float, object]] = {}
        self._lock = threading.Lock()

    def get(self, key: str):
        with self._lock:
            item = self._store.get(key)
            if item is None:
                return None
            expires_at, value = item
            if time.monotonic() > expires_at:
                self._store.pop(key, None)
                return None
            return value

    def set(self, key: str, value) -> None:
        with self._lock:
            self._store[key] = (time.monotonic() + self._ttl, value)
            if len(self._store) > self._max:
                self._store = dict(
                    sorted(self._store.items(), key=lambda kv: kv[1][0])[: self._max]
                )

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
