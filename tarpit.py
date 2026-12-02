"""AXION Bounded Asynchronous Socket Tarpit (Self-DoS Protection + Latency Jitter)."""

import asyncio
import random
import time
from collections import defaultdict
from typing import AsyncGenerator, Dict
from config import (
    TARPIT_DELAY_SECONDS,
    TARPIT_MAX_HOLD_SECONDS,
    TARPIT_PER_IP_CONCURRENCY,
    TARPIT_GLOBAL_CONCURRENCY,
)


class TarpitManager:
    """Enforces per-IP and global concurrency budgets for tarpitted connections."""

    def __init__(
        self,
        per_ip_limit: int = TARPIT_PER_IP_CONCURRENCY,
        global_limit: int = TARPIT_GLOBAL_CONCURRENCY,
    ):
        self.per_ip_limit = per_ip_limit
        self.global_limit = global_limit
        self._active_global = 0
        self._active_per_ip: Dict[str, int] = defaultdict(int)

    def acquire(self, client_ip: str) -> bool:
        if self._active_global >= self.global_limit:
            return False
        if self._active_per_ip[client_ip] >= self.per_ip_limit:
            return False
        self._active_global += 1
        self._active_per_ip[client_ip] += 1
        return True

    def release(self, client_ip: str) -> None:
        if self._active_global > 0:
            self._active_global -= 1
        if self._active_per_ip[client_ip] > 0:
            self._active_per_ip[client_ip] -= 1
            if self._active_per_ip[client_ip] == 0:
                del self._active_per_ip[client_ip]

    def stats(self) -> Dict[str, int]:
        return {
            "active_tarpit_connections": self._active_global,
            "unique_tarpit_ips": len(self._active_per_ip),
        }


tarpit_manager = TarpitManager()


async def slow_stream_sink(
    full_text: str,
    delay_seconds: float = TARPIT_DELAY_SECONDS,
    client_ip: str = "unknown",
    max_hold_seconds: float = TARPIT_MAX_HOLD_SECONDS,
) -> AsyncGenerator[bytes, None]:
    """
    Trickles data line-by-line with jittered artificial delay, bounded by
    max_hold_seconds, per-IP concurrency, and global tarpit budget.
    """
    acquired = tarpit_manager.acquire(client_ip)
    start_time = time.monotonic()
    lines = full_text.split("\n")

    try:
        if not acquired:
            # Budget exhausted: flush immediately without sleeping to prevent self-DoS
            yield full_text.encode("utf-8")
            return

        for idx, line in enumerate(lines):
            yield (line + ("\n" if idx < len(lines) - 1 else "")).encode("utf-8")
            elapsed = time.monotonic() - start_time
            if elapsed >= max_hold_seconds:
                # Flush remaining lines without further sleep
                if idx + 1 < len(lines):
                    rest = "\n".join(lines[idx + 1 :])
                    if rest:
                        yield rest.encode("utf-8")
                break
            if idx < len(lines) - 1:
                jitter = delay_seconds * random.uniform(0.7, 1.3)
                remaining_budget = max(0.0, max_hold_seconds - elapsed)
                await asyncio.sleep(min(jitter, remaining_budget))
    finally:
        if acquired:
            tarpit_manager.release(client_ip)
