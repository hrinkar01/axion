"""AXION In-Memory Anti-Denial-of-Wallet Response Cache."""

import hashlib
from typing import Dict, Any, Optional, Tuple
from config import CACHE_MAX_ENTRIES


class ResponseCache:
    """In-memory cache to serve repeated scanner payloads in 0ms with zero token/CPU cost."""

    def __init__(self, max_size: int = CACHE_MAX_ENTRIES):
        self._cache: Dict[str, Tuple[int, Dict[str, str], str]] = {}
        self.max_size = max_size
        self.hits = 0
        self.misses = 0

    def _make_key(self, method: str, path: str, query: str, body: bytes = b"") -> str:
        raw = f"{method.upper()}:{path}:{query}:{hashlib.md5(body).hexdigest()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def get(self, method: str, path: str, query: str, body: bytes = b"") -> Optional[Tuple[int, Dict[str, str], str]]:
        key = self._make_key(method, path, query, body)
        if key in self._cache:
            self.hits += 1
            return self._cache[key]
        self.misses += 1
        return None

    def set(self, method: str, path: str, query: str, status_code: int, headers: Dict[str, str], body: str, raw_body: bytes = b""):
        key = self._make_key(method, path, query, raw_body)
        if len(self._cache) >= self.max_size:
            # Simple eviction of the oldest entry
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]
        self._cache[key] = (status_code, headers, body)

    def stats(self) -> Dict[str, Any]:
        return {
            "cached_responses": len(self._cache),
            "cache_hits": self.hits,
            "cache_misses": self.misses
        }


# Global shared cache instance
cache = ResponseCache()

