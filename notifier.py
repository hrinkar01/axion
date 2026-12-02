"""AXION Real-Time Security Alert Notifier (Shared HTTP Client + Debounce)."""

import os
import time
import httpx
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Tuple
from config import ALERT_DEBOUNCE_SECONDS

WEBHOOK_URL = os.getenv("AXION_ALERT_WEBHOOK", "")

_shared_client: Optional[httpx.AsyncClient] = None
# Maps (attacker_ip, path) -> (last_sent_monotonic, suppressed_count)
_alert_tracker: Dict[Tuple[str, str], Tuple[float, int]] = {}


def get_shared_client() -> httpx.AsyncClient:
    global _shared_client
    if _shared_client is None or _shared_client.is_closed:
        _shared_client = httpx.AsyncClient(timeout=3.0)
    return _shared_client


async def close_shared_client() -> None:
    global _shared_client
    if _shared_client is not None and not _shared_client.is_closed:
        await _shared_client.aclose()
        _shared_client = None


def _should_send_alert(attacker_ip: str, path: str, window: float = ALERT_DEBOUNCE_SECONDS) -> Tuple[bool, int]:
    """Debounces repeated alerts for the same (IP, path) within the configured window."""
    key = (attacker_ip, path)
    now = time.monotonic()
    entry = _alert_tracker.get(key)
    if entry is None:
        _alert_tracker[key] = (now, 0)
        return True, 0

    last_sent, suppressed = entry
    if (now - last_sent) < window:
        _alert_tracker[key] = (last_sent, suppressed + 1)
        return False, suppressed + 1

    _alert_tracker[key] = (now, 0)
    return True, suppressed


async def send_discord_alert(
    attacker_ip: str,
    path: str,
    attack_type: str,
    seeded_tokens: Optional[Dict[str, str]] = None,
    webhook_url: Optional[str] = None,
) -> bool:
    """Dispatches a debounced rich embed alert to a Discord channel asynchronously."""
    url = webhook_url or WEBHOOK_URL
    if not url:
        return False

    should_send, suppressed = _should_send_alert(attacker_ip, path)
    if not should_send:
        return False

    fields = [
        {"name": "Attacker IP", "value": f"`{attacker_ip}`", "inline": True},
        {"name": "Attack Classification", "value": f"**{attack_type}**", "inline": True},
        {"name": "Target Path", "value": f"`/{path}`", "inline": False},
        {"name": "Timestamp", "value": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), "inline": True},
    ]

    if suppressed > 0:
        fields.append({
            "name": "Aggregated Hits",
            "value": f"+{suppressed} repeated probes suppressed in debounce window",
            "inline": True,
        })

    if seeded_tokens:
        token_lines = "\n".join([f"• **{k}**: `{v}`" for k, v in seeded_tokens.items()])
        fields.append({
            "name": "🚨 Seeded Canary Honeytokens",
            "value": token_lines,
            "inline": False,
        })

    payload = {
        "username": "AXION Cyber Deception Gateway",
        "avatar_url": "https://img.icons8.com/color/96/shield.png",
        "embeds": [{
            "title": "⚠️ INTRUSION ATTEMPT TRAPPED & SHIELDED",
            "color": 0xFF0033 if attack_type != "UNKNOWN_PROBE" else 0xFFA500,
            "description": "An adversary or automated vulnerability scanner triggered an AXION deception trap.",
            "fields": fields,
            "footer": {"text": "AXION Autonomous AI Honeynet Defense"},
        }],
    }

    try:
        client = get_shared_client()
        await client.post(url, json=payload)
        return True
    except Exception:
        return False


async def send_canary_tripwire_alert(
    token_info: Dict[str, Any],
    webhook_url: Optional[str] = None,
) -> bool:
    """High-priority un-debounced alert when a seeded Canary Honeytoken is actually used."""
    url = webhook_url or WEBHOOK_URL
    if not url:
        return False

    payload = {
        "username": "AXION Canary Tripwire",
        "embeds": [{
            "title": "🔥 CANARY HONEYTOKEN TRIGGERED!",
            "color": 0xDC2626,
            "description": "A seeded decoy credential was actively used against the tripwire endpoint.",
            "fields": [
                {"name": "Token Type", "value": f"**{token_info['token_type']}**", "inline": True},
                {"name": "Seeded For IP", "value": f"`{token_info['seeded_for_ip']}`", "inline": True},
                {"name": "Triggered By IP", "value": f"`{token_info['triggered_by_ip']}`", "inline": True},
                {"name": "Trigger Count", "value": str(token_info["triggered_count"]), "inline": True},
            ],
            "footer": {"text": "AXION High-Fidelity Attribution"},
        }],
    }

    try:
        client = get_shared_client()
        await client.post(url, json=payload)
        return True
    except Exception:
        return False


async def send_slack_alert(
    attacker_ip: str,
    path: str,
    attack_type: str,
    webhook_url: Optional[str] = None,
) -> bool:
    """Dispatches a debounced incoming webhook alert to a Slack channel."""
    url = webhook_url or WEBHOOK_URL
    if not url:
        return False

    should_send, suppressed = _should_send_alert(attacker_ip, path)
    if not should_send:
        return False

    suffix = f" (+{suppressed} aggregated)" if suppressed > 0 else ""
    payload = {
        "text": f"🚨 *[AXION TRAP TRIGGERED]* Hostile probe from `{attacker_ip}` on `/{path}` ({attack_type}){suffix}"
    }

    try:
        client = get_shared_client()
        await client.post(url, json=payload)
        return True
    except Exception:
        return False
