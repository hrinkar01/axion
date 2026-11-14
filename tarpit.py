import asyncio
from typing import AsyncGenerator

async def slow_stream_sink(full_text: str, delay_seconds: float = 1.0) -> AsyncGenerator[bytes, None]:
    """
    Trickles data line-by-line with an artificial delay.
    Keeps the attacker's TCP socket open and exhausts scanner threads.
    """
    lines = full_text.split("\n")
    for line in lines:
        yield (line + "\n").encode("utf-8")
        await asyncio.sleep(delay_seconds)

    