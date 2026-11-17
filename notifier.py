"""AXION Real-Time Security Alert Notifier.

Sends instant rich webhook notifications to Discord, Slack, or generic HTTP endpoints
whenever an attack is shielded or a Canary Honeytoken is seeded.
"""

import os
import httpx
from datetime import datetime
from typing import Dict, Any, Optional

WEBHOOK_URL = os.getenv("AXION_ALERT_WEBHOOK", "")


async def send_discord_alert(
    attacker_ip: str,
    path: str,
    attack_type: str,
    seeded_tokens: Optional[Dict[str, str]] = None,
    webhook_url: Optional[str] = None
):
    """Dispatches a rich embed alert to a Discord channel asynchronously."""
    url = webhook_url or WEBHOOK_URL
    if not url:
        return

    fields = [
        {"name": "Attacker IP", "value": f"`{attacker_ip}`", "inline": True},
        {"name": "Attack Classification", "value": f"**{attack_type}**", "inline": True},
        {"name": "Target Path", "value": f"`/{path}`", "inline": False},
        {"name": "Timestamp", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"), "inline": True},
    ]

    if seeded_tokens:
        token_lines = "\n".join([f"• **{k}**: `{v}`" for k, v in seeded_tokens.items()])
        fields.append({
            "name": "🚨 Seeded Canary Honeytokens",
            "value": token_lines,
            "inline": False
        })

    payload = {
        "username": "AXION Cyber Deception Gateway",
        "avatar_url": "https://img.icons8.com/color/96/shield.png",
        "embeds": [{
            "title": "⚠️ INTRUSION ATTEMPT TRAPPED & SHIELDED",
            "color": 0xFF0033 if attack_type != "UNKNOWN_PROBE" else 0xFFA500,
            "description": "An adversary or automated vulnerability scanner triggered an AXION deception trap.",
            "fields": fields,
            "footer": {"text": "AXION Autonomous AI Honeynet Defense"}
        }]
    }

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            await client.post(url, json=payload)
    except Exception as err:
        print(f"⚠️ [WEBHOOK FAILED] Could not dispatch alert: {err}")


async def send_slack_alert(
    attacker_ip: str,
    path: str,
    attack_type: str,
    webhook_url: Optional[str] = None
):
    """Dispatches an incoming webhook alert to a Slack channel."""
    url = webhook_url or WEBHOOK_URL
    if not url:
        return

    payload = {
        "text": f"🚨 *[AXION TRAP TRIGGERED]* Hostile probe from `{attacker_ip}` on `/{path}` ({attack_type})"
    }

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            await client.post(url, json=payload)
    except Exception:
        pass
