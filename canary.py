"""AXION Canary Honeytoken Vault (Async SQLite via aiosqlite + Tripwire Lookup)."""

import secrets
import sqlite3
from datetime import datetime, timezone
from typing import Optional, Dict, Any
import aiosqlite

DB_NAME = "honeytokens.db"


def _make_token_string(token_type: str) -> str:
    if token_type == "AWS_KEY":
        return f"AKIA{secrets.token_hex(8).upper()}"
    elif token_type == "GITHUB_TOKEN":
        return f"ghp_{secrets.token_hex(18)}"
    elif token_type == "STRIPE_KEY":
        return f"sk_live_{secrets.token_hex(12)}"
    elif token_type == "OPENAI_KEY":
        return f"sk-proj-{secrets.token_hex(24)}"
    elif token_type == "JWT_SECRET":
        return secrets.token_hex(32)
    return f"key_{secrets.token_hex(16)}"


def init_canary_db(db_path: str = DB_NAME) -> None:
    """Synchronous DB initialization (used at startup or CLI)."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS honeytokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT UNIQUE,
            token_type TEXT,
            attacker_ip TEXT,
            target_path TEXT,
            created_at TEXT,
            triggered_count INTEGER DEFAULT 0,
            last_triggered_at TEXT
        )
    """)
    # Migrate existing tables if columns are missing
    cursor.execute("PRAGMA table_info(honeytokens)")
    cols = {row[1] for row in cursor.fetchall()}
    if "triggered_count" not in cols:
        cursor.execute("ALTER TABLE honeytokens ADD COLUMN triggered_count INTEGER DEFAULT 0")
    if "last_triggered_at" not in cols:
        cursor.execute("ALTER TABLE honeytokens ADD COLUMN last_triggered_at TEXT")
    conn.commit()
    conn.close()


async def init_canary_db_async(db_path: str = DB_NAME) -> None:
    """Async DB initialization using aiosqlite."""
    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS honeytokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT UNIQUE,
                token_type TEXT,
                attacker_ip TEXT,
                target_path TEXT,
                created_at TEXT,
                triggered_count INTEGER DEFAULT 0,
                last_triggered_at TEXT
            )
        """)
        async with db.execute("PRAGMA table_info(honeytokens)") as cursor:
            rows = await cursor.fetchall()
            cols = {row[1] for row in rows}
        if "triggered_count" not in cols:
            await db.execute("ALTER TABLE honeytokens ADD COLUMN triggered_count INTEGER DEFAULT 0")
        if "last_triggered_at" not in cols:
            await db.execute("ALTER TABLE honeytokens ADD COLUMN last_triggered_at TEXT")
        await db.commit()


async def generate_canary_key_async(
    attacker_ip: str, path: str, token_type: str = "AWS_KEY", db_path: str = DB_NAME
) -> str:
    """Generates an authentic decoy token and persists it asynchronously via aiosqlite."""
    token = _make_token_string(token_type)
    now = datetime.now(timezone.utc).isoformat()
    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            """
            INSERT INTO honeytokens (token, token_type, attacker_ip, target_path, created_at, triggered_count)
            VALUES (?, ?, ?, ?, ?, 0)
            """,
            (token, token_type, attacker_ip, path, now),
        )
        await db.commit()
    return token


async def trigger_canary_token_async(
    token: str, caller_ip: str, db_path: str = DB_NAME
) -> Optional[Dict[str, Any]]:
    """
    Tripwire lookup: checks if a token exists in the vault, increments its trigger count,
    and returns its attribution metadata if found.
    """
    now = datetime.now(timezone.utc).isoformat()
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT token, token_type, attacker_ip, target_path, created_at, triggered_count "
            "FROM honeytokens WHERE token = ?",
            (token,),
        ) as cursor:
            row = await cursor.fetchone()
            if row is None:
                return None
            new_count = (row["triggered_count"] or 0) + 1
            await db.execute(
                "UPDATE honeytokens SET triggered_count = ?, last_triggered_at = ? WHERE token = ?",
                (new_count, now, token),
            )
            await db.commit()
            return {
                "token": row["token"],
                "token_type": row["token_type"],
                "seeded_for_ip": row["attacker_ip"],
                "triggered_by_ip": caller_ip,
                "target_path": row["target_path"],
                "created_at": row["created_at"],
                "triggered_count": new_count,
                "last_triggered_at": now,
            }


def generate_canary_key(
    attacker_ip: str, path: str, token_type: str = "AWS_KEY", db_path: str = DB_NAME
) -> str:
    """Synchronous helper for CLI/tests."""
    token = _make_token_string(token_type)
    now = datetime.now(timezone.utc).isoformat()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO honeytokens (token, token_type, attacker_ip, target_path, created_at, triggered_count)
        VALUES (?, ?, ?, ?, ?, 0)
        """,
        (token, token_type, attacker_ip, path, now),
    )
    conn.commit()
    conn.close()
    return token
