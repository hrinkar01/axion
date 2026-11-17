"""AXION AI Generative Illusion Engine.

Uses JSON-Schema prompt virtualization (Galah/Beelzebub architecture)
paired with Canary Honeytoken injection and an intelligent local synthesizer.
"""

import json
import httpx
from typing import Dict, Tuple
from config import SERVER_NAME, SERVER_PERSONA, DEFAULT_SERVER_HEADER, OLLAMA_URL, OLLAMA_MODEL
from canary import generate_canary_key


SYSTEM_PROMPT_TEMPLATE = """You are a vulnerable backend server simulating: {persona}
An attacker/scanner sent an HTTP request:
- Method: {method}
- Path: /{path}
- Query Parameters: {query}

Generate a believable HTTP server response as this vulnerable application.
Do NOT explain yourself. Do NOT output markdown formatting, backticks, or prose.
Respond strictly in the following JSON format:
{{
  "status_code": 200,
  "headers": {{
    "Content-Type": "application/json",
    "Server": "{server_header}"
  }},
  "body": "..."
}}
"""


async def _query_ollama(prompt: str) -> Dict:
    """Attempts to query a local Ollama model (e.g. qwen2.5 or llama3.2)."""
    async with httpx.AsyncClient(timeout=4.0) as client:
        res = await client.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }
        )
        if res.status_code == 200:
            raw_response = res.json().get("response", "{}")
            return json.loads(raw_response)
    return {}


def _synthesize_local_illusion(method: str, path: str, query: str, attacker_ip: str) -> Tuple[int, Dict[str, str], str]:
    """
    Intelligent local heuristic synthesizer that matches the company persona
    and embeds real Canary tokens when no LLM is running or on LLM timeout.
    """
    low_path = path.lower()
    low_query = query.lower()

    # 1. Sensitive Config / .env Probe -> Inject Full Canary Suite
    if any(s in low_path for s in [".env", "config", ".git", ".aws"]):
        aws_key = generate_canary_key(attacker_ip, path, "AWS_KEY")
        github_token = generate_canary_key(attacker_ip, path, "GITHUB_TOKEN")
        stripe_key = generate_canary_key(attacker_ip, path, "STRIPE_KEY")
        jwt_secret = generate_canary_key(attacker_ip, path, "JWT_SECRET")

        body = (
            f"# {SERVER_NAME} - Environment Configuration (staging)\n"
            f"NODE_ENV=staging\n"
            f"PORT=8000\n"
            f"DATABASE_URL=postgresql://apex_user:P@ssw0rd2026@staging-db.internal:5432/apex_core\n"
            f"JWT_SECRET={jwt_secret}\n"
            f"AWS_REGION=us-east-1\n"
            f"AWS_ACCESS_KEY_ID={aws_key}\n"
            f"# CI/CD Deploy Token\n"
            f"GITHUB_DEPLOY_TOKEN={github_token}\n"
            f"STRIPE_SECRET_KEY={stripe_key}\n"
        )
        headers = {
            "Content-Type": "text/plain; charset=utf-8",
            "Server": DEFAULT_SERVER_HEADER,
            "X-Powered-By": "Express"
        }
        return 200, headers, body

    # 2. SQL Injection Attempt -> Realistic PostgreSQL Database Crash
    elif any(sig in low_path or sig in low_query for sig in ["union", "select", "' or 1=1", "--", "sleep("]):
        body = (
            "{\n"
            '  "error": "Internal Server Error",\n'
            '  "code": "PG_42601",\n'
            f'  "detail": "syntax error at or near \\"UNION\\" in query: SELECT id, username, email FROM users WHERE id = \'{query}\'",\n'
            f'  "service": "{SERVER_NAME}",\n'
            '  "trace": "at PostgresClient.query (/app/src/db/client.js:48:19)"\n'
            "}\n"
        )
        headers = {
            "Content-Type": "application/json",
            "Server": DEFAULT_SERVER_HEADER,
            "X-Powered-By": "Express"
        }
        return 500, headers, body

    # 3. Path Traversal -> Simulated Linux Users
    elif any(sig in low_path or sig in low_query for sig in ["../", "..\\", "etc/passwd"]):
        body = (
            "root:x:0:0:root:/root:/bin/bash\n"
            "daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n"
            "node:x:1000:1000:NodeJS App:/home/node:/bin/bash\n"
            "apex_service:x:1001:1001:Apex Gateway:/home/apex:/bin/bash\n"
        )
        headers = {
            "Content-Type": "text/plain; charset=utf-8",
            "Server": DEFAULT_SERVER_HEADER
        }
        return 200, headers, body

    # 4. Recon / API Endpoints -> Believable Staging JSON
    else:
        body = json.dumps({
            "service": SERVER_NAME,
            "status": "online",
            "environment": "staging",
            "version": "2.4.1-rc3",
            "endpoints": [
                "/api/v1/auth",
                "/api/v1/accounts",
                "/api/v1/internal/health",
                "/api/v1/debug/metrics"
            ],
            "message": "Authentication required for private staging endpoints."
        }, indent=2)
        headers = {
            "Content-Type": "application/json",
            "Server": DEFAULT_SERVER_HEADER
        }
        return 200, headers, body


async def generate_ai_illusion(method: str, path: str, query: str, attacker_ip: str) -> Tuple[int, Dict[str, str], str]:
    """
    Main illusion generator:
    1. Tries local LLM (Ollama) with JSON schema.
    2. Falls back seamlessly to the persona synthesizer if LLM is offline.
    """
    prompt = SYSTEM_PROMPT_TEMPLATE.format(
        persona=SERVER_PERSONA,
        method=method.upper(),
        path=path,
        query=query,
        server_header=DEFAULT_SERVER_HEADER
    )

    try:
        data = await _query_ollama(prompt)
        if "status_code" in data and "body" in data:
            status_code = int(data.get("status_code", 200))
            headers = data.get("headers", {})
            headers.setdefault("Server", DEFAULT_SERVER_HEADER)
            body = data.get("body", "")
            if isinstance(body, (dict, list)):
                body = json.dumps(body, indent=2)
            return status_code, headers, str(body)
    except Exception:
        pass  # Seamless fallback

    # Intelligent Fallback
    return _synthesize_local_illusion(method, path, query, attacker_ip)
