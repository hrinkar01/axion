"""AXION Networking & Structured JSON Logging Utilities."""

import json
import logging
from datetime import datetime, timezone
from starlette.requests import Request
from config import TRUSTED_PROXIES

logger = logging.getLogger("axion")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def get_client_ip(request: Request) -> str:
    """
    Extracts the real client IP, honoring X-Forwarded-For only when the
    immediate peer is in TRUSTED_PROXIES.
    """
    peer_ip = request.client.host if request.client else "unknown"
    if peer_ip in TRUSTED_PROXIES:
        xff = request.headers.get("x-forwarded-for")
        if xff:
            # Left-most IP is the original client
            first_ip = xff.split(",")[0].strip()
            if first_ip:
                return first_ip
    return peer_ip


def log_event(event: str, **fields) -> None:
    """Emits a structured JSON log line."""
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **fields,
    }
    logger.info(json.dumps(payload, default=str))
