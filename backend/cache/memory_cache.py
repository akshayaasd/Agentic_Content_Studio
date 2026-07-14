"""
cache/memory_cache.py
─────────────────────
A thread-safe, in-memory TTL cache.

No external dependencies — items expire automatically on the next `get()`.
A background sweep is NOT performed; stale entries are evicted lazily to keep
the implementation simple and dependency-free.
"""
import threading
import time
from typing import Any, Optional


class MemoryCache:
    """
    Simple key-value store with per-entry time-to-live semantics.

    Storage format:  {key: (value, expiry_unix_timestamp)}
    Thread safety:   a single RLock guards all mutations.
    """

    def __init__(self) -> None:
        self._store: dict[str, tuple[Any, float]] = {}
        self._lock = threading.RLock()

    # ── Public API ─────────────────────────────────────────────────────────────

    def set(self, key: str, value: Any, ttl_seconds: int) -> None:
        """
        Store *value* under *key* with a TTL of *ttl_seconds*.

        Overwrites any existing entry for the same key.
        """
        expiry = time.monotonic() + ttl_seconds
        with self._lock:
            self._store[key] = (value, expiry)

    def get(self, key: str) -> Optional[Any]:
        """
        Retrieve the value stored under *key*.

        Returns ``None`` if the key does not exist **or** has expired.
        Expired entries are evicted on access (lazy eviction).
        """
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            value, expiry = entry
            if time.monotonic() > expiry:
                # Lazy eviction: remove the stale entry
                del self._store[key]
                return None
            return value

    def delete(self, key: str) -> None:
        """Remove *key* from the cache (no-op if it does not exist)."""
        with self._lock:
            self._store.pop(key, None)

    def clear(self) -> None:
        """Evict all entries regardless of expiry."""
        with self._lock:
            self._store.clear()

    def __len__(self) -> int:
        """Return the number of entries currently in the store (including stale)."""
        with self._lock:
            return len(self._store)


# ── Module-level singleton ──────────────────────────────────────────────────────
# Import and use this instance everywhere instead of creating new ones.
cache = MemoryCache()
