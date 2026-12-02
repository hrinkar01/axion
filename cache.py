"""AXION In-Memory Anti-Denial-of-Wallet Response Cache (LRU + TTL + Size Accounting)."""

import hashlib
import time
from collections import OrderedDict
from typing import Dict, Any, Optional, Tuple
from config import CACHE_MAX_ENTRIES, CACHE_TTL_SECONDS, CACHE_MAX_BYTES


class ResponseCache:
    """In-memory LRU cache with TTL and byte-size accounting to serve repeated templates in <1ms."""

    def __init__(
        self,
        max_size: int = CACHE_MAX_ENTRIES,
        ttl_seconds: float = CACHE_TTL_SECONDS,
        max_bytes: int = CACHE_MAX_BYTES,
    ):
        # Stores key -> (status_code, headers, body, inserted_at, size_bytes)
        self._cache: OrderedDict[str, Tuple[int, Dict[str, str], str, float, int]] = OrderedDict()
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.max_bytes = max_bytes
        self.current_bytes = 0
        self.hits = 0
        self.misses = 0

    def _make_key(self, method: str, path: str, query: str, body: bytes = b"") -> str:
        raw = f"{method.upper()}:{path}:{query}:{hashlib.md5(body).hexdigest()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _evict_key(self, key: str) -> None:
        entry = self._cache.pop(key, None)
        if entry is not None:
            self.current_bytes -= entry[4]

    def get(
        self, method: str, path: str, query: str, body: bytes = b""
    ) -> Optional[Tuple[int, Dict[str, str], str]]:
        key = self._make_key(method, path, query, body)
        entry = self._cache.get(key)
        if entry is None:
            self.misses += 1
            return None

        status_code, headers, resp_body, inserted_at, _ = entry
        if (time.monotonic() - inserted_at) > self.ttl_seconds:
            self._evict_key(key)
            self.misses += 1
            return None

        # True LRU: move accessed item to the most-recently-used end
        self._cache.move_to_end(key)
        self.hits += 1
        return status_code, headers, resp_body

    def set(
        self,
        method: str,
        path: str,
        query: str,
        status_code: int,
        headers: Dict[str, str],
        body: str,
        raw_body: bytes = b"",
    ) -> None:
        key = self._make_key(method, path, query, raw_body)
        size_bytes = len(body.encode("utf-8"))

        if size_bytes > self.max_bytes:
            return

        if key in self._cache:
            self._evict_key(key)

        while self._cache and (
            len(self._cache) >= self.max_size or (self.current_bytes + size_bytes) > self.max_bytes
        ):
            oldest_key, oldest_val = self._cache.popitem(last=False)
            self.current_bytes -= oldest_val[4]

        self._cache[key] = (status_code, dict(headers), body, time.monotonic(), size_bytes)
        self.current_bytes += size_bytes

    def stats(self) -> Dict[str, Any]:
        return {
            "cached_responses": len(self._cache),
            "cache_bytes": self.current_bytes,
            "cache_hits": self.hits,
            "cache_misses": self.misses,
        }


# Global shared cache instance
cache = ResponseCache()
