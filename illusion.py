"""AXION AI Generative Illusion Engine.

Uses JSON-Schema prompt virtualization (Galah/Beelzebub architecture)
paired with serve-time Canary Honeytoken injection and randomized local personas.
"""

import json
import random
from typing import Dict, Tuple
from config import SERVER_NAME, SERVER_PERSONA, OLLAMA_URL, OLLAMA_MODEL
from canary import generate_canary_key_async
from notifier import get_shared_client


_SERVER_HEADERS = [
    "nginx/1.22.0 (Ubuntu)",
    "nginx/1.24.0 (Debian)",
    "Apache/2.4.57 (Ubuntu)",
    "cloudflare",
    "openresty/1.21.4.1",
]

_POWERED_BY = ["Express", "PHP/8.2.10", "ASP.NET", "Next.js"]

_STAGING_VERSIONS = ["2.4.1-rc3", "2.4.0-beta.2", "3.0.0-alpha.4", "1.19.8-staging"]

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
    """Attempts to query a local Ollama model using the shared async HTTP client."""
    client = get_shared_client()
    res = await client.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        },
        timeout=4.0,
    )
    if res.status_code == 200:
        raw_response = res.json().get("response", "{}")
        return json.loads(raw_response)
    return {}


def _synthesize_local_template(method: str, path: str, query: str) -> Tuple[int, Dict[str, str], str]:
    """
    Intelligent local heuristic synthesizer that returns a cacheable template
    with {{TOKEN}} placeholders and randomized headers/versions to prevent fingerprinting.
    """
    low_path = path.lower()
    low_query = query.lower()
    server_hdr = random.choice(_SERVER_HEADERS)

    # 1. Sensitive Config / .env Probe -> Template with Canary Placeholders
    if any(s in low_path for s in [".env", "config", ".git", ".aws"]):
        body = (
            f"# {SERVER_NAME} - Environment Configuration (staging)\n"
            f"NODE_ENV=staging\n"
            f"PORT={random.choice([8000, 8080, 3000])}\n"
            f"DATABASE_URL=postgresql://apex_user:P@ssw0rd2026@staging-db.internal:5432/apex_core\n"
            f"JWT_SECRET={{{{JWT_SECRET}}}}\n"
            f"AWS_REGION={random.choice(['us-east-1', 'us-west-2', 'eu-west-1'])}\n"
            f"AWS_ACCESS_KEY_ID={{{{AWS_KEY}}}}\n"
            f"# CI/CD Deploy Token\n"
            f"GITHUB_DEPLOY_TOKEN={{{{GITHUB_TOKEN}}}}\n"
            f"STRIPE_SECRET_KEY={{{{STRIPE_KEY}}}}\n"
        )
        headers = {
            "Content-Type": "text/plain; charset=utf-8",
            "Server": server_hdr,
            "X-Powered-By": random.choice(_POWERED_BY),
        }
        return 200, headers, body

    # 2. SQL Injection Attempt -> Realistic PostgreSQL Database Crash
    elif any(sig in low_path or sig in low_query for sig in ["union", "select", "' or 1=1", "--", "sleep("]):
        line_no = random.randint(40, 120)
        body = (
            "{\n"
            '  "error": "Internal Server Error",\n'
            '  "code": "PG_42601",\n'
            f'  "detail": "syntax error at or near \\"UNION\\" in query: SELECT id, username, email FROM users WHERE id = \'{query}\'",\n'
            f'  "service": "{SERVER_NAME}",\n'
            f'  "trace": "at PostgresClient.query (/app/src/db/client.js:{line_no}:19)"\n'
            "}\n"
        )
        headers = {
            "Content-Type": "application/json",
            "Server": server_hdr,
            "X-Powered-By": random.choice(_POWERED_BY),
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
            "Server": server_hdr,
        }
        return 200, headers, body

    # 4. Recon / API Endpoints -> Believable Staging JSON
    else:
        body = json.dumps(
            {
                "service": SERVER_NAME,
                "status": "online",
                "environment": "staging",
                "version": random.choice(_STAGING_VERSIONS),
                "endpoints": [
                    "/api/v1/auth",
                    "/api/v1/accounts",
                    "/api/v1/internal/health",
                    "/api/v1/debug/metrics",
                ],
                "message": "Authentication required for private staging endpoints.",
            },
            indent=2,
        )
        headers = {
            "Content-Type": "application/json",
            "Server": server_hdr,
        }
        return 200, headers, body


async def inject_canary_tokens(
    body: str, attacker_ip: str, path: str
) -> Tuple[str, Dict[str, str]]:
    """
    Replaces {{TOKEN_TYPE}} placeholders in a cached or freshly generated template
    with per-attacker Canary Honeytokens at serve time.
    """
    seeded: Dict[str, str] = {}
    placeholders = {
        "{{AWS_KEY}}": "AWS_KEY",
        "{{GITHUB_TOKEN}}": "GITHUB_TOKEN",
        "{{STRIPE_KEY}}": "STRIPE_KEY",
        "{{JWT_SECRET}}": "JWT_SECRET",
    }
    rendered = body
    for placeholder, token_type in placeholders.items():
        if placeholder in rendered:
            token = await generate_canary_key_async(attacker_ip, path, token_type)
            rendered = rendered.replace(placeholder, token)
            seeded[token_type] = token
    return rendered, seeded


async def generate_ai_illusion(
    method: str, path: str, query: str, attacker_ip: str = "unknown"
) -> Tuple[int, Dict[str, str], str]:
    """
    Main illusion template generator:
    1. Tries local LLM (Ollama) with JSON schema.
    2. Falls back seamlessly to the randomized local template synthesizer.
    Note: Returns a template; callers should run inject_canary_tokens() at serve time.
    """
    server_hdr = random.choice(_SERVER_HEADERS)
    prompt = SYSTEM_PROMPT_TEMPLATE.format(
        persona=SERVER_PERSONA,
        method=method.upper(),
        path=path,
        query=query,
        server_header=server_hdr,
    )

    try:
        data = await _query_ollama(prompt)
        if "status_code" in data and "body" in data:
            status_code = int(data.get("status_code", 200))
            headers = data.get("headers", {})
            headers.setdefault("Server", server_hdr)
            body = data.get("body", "")
            if isinstance(body, (dict, list)):
                body = json.dumps(body, indent=2)
            return status_code, headers, str(body)
    except Exception:
        pass  # Seamless fallback

    return _synthesize_local_template(method, path, query)
