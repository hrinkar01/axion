# canary.py
import sqlite3
import secrets
from datetime import datetime

DB_NAME = "honeytokens.db"

def init_canary_db():
    """Creates the SQLite table to track deployed honeytokens."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS honeytokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT UNIQUE,
            token_type TEXT,
            attacker_ip TEXT,
            target_path TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def generate_canary_key(attacker_ip: str, path: str, token_type: str = "AWS_KEY") -> str:
    """Generates an authentic decoy token for any major cloud/API service."""
    
    # 1. Match the exact real-world pattern of each platform
    if token_type == "AWS_KEY":
        token = f"AKIA{secrets.token_hex(8).upper()}"
    elif token_type == "GITHUB_TOKEN":
        token = f"ghp_{secrets.token_hex(18)}"
    elif token_type == "STRIPE_KEY":
        token = f"sk_live_{secrets.token_hex(12)}"
    elif token_type == "OPENAI_KEY":
        token = f"sk-proj-{secrets.token_hex(24)}"
    elif token_type == "JWT_SECRET":
        token = secrets.token_hex(32)
    else:
        token = f"key_{secrets.token_hex(16)}"

    # 2. Track every single one in SQLite tied to the attacker's IP
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO honeytokens (token, token_type, attacker_ip, target_path, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (token, token_type, attacker_ip, path, datetime.now().isoformat()))
    conn.commit()
    conn.close()

    return token