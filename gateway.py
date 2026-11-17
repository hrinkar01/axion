"""AXION Standalone AI Deception Gateway.

Acts as an autonomous, high-interaction honeypot node that traps scanners,
seeds dynamic Canary honeytokens, and neutralizes botnets using an adaptive tarpit.
"""

from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse

from classifier import classify_request
from illusion import generate_ai_illusion
from canary import init_canary_db
from tarpit import slow_stream_sink
from cache import cache
from notifier import send_discord_alert
from config import SERVER_NAME, ENABLE_TARPIT, TARPIT_DELAY_SECONDS

app = FastAPI(title=f"AXION - {SERVER_NAME}", docs_url=None, redoc_url=None)

# Initialize Canary SQLite database on startup
init_canary_db()


@app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD"])
async def honeypot_trap(full_path: str, request: Request):
    """
    Wildcard route that captures all inbound traffic on the decoy node.
    Evaluates intent, checks the anti-DoS cache, synthesizes AI illusions,
    and applies adaptive tarpitting to hostile actors.
    """
    method = request.method
    query_string = str(request.query_params)
    attacker_ip = request.client.host if request.client else "unknown"
    raw_body = await request.body()

    # Step 1: Classify Attack Vector
    attack_type = classify_request(full_path, query_string)

    # Step 2: Check Anti-Denial-of-Wallet In-Memory Cache (<1ms)
    cached = cache.get(method, full_path, query_string, raw_body)
    if cached:
        status_code, headers, body = cached
        print(f"\n⚡ [CACHE HIT 0ms] IP: {attacker_ip} -> /{full_path} (Served at $0 cost)")
    else:
        # Step 3: Synthesize Context-Aware Deception via AI Engine
        status_code, headers, body = await generate_ai_illusion(
            method=method,
            path=full_path,
            query=query_string,
            attacker_ip=attacker_ip
        )
        cache.set(method, full_path, query_string, status_code, headers, body, raw_body)
        print(f"\n🚨 [TRAP TRIGGERED] IP: {attacker_ip} probed /{full_path}")
        print(f"   └── Classified: {attack_type} | Status: {status_code}")

        # Fire real-time Discord/Slack webhook alert asynchronously
        if attack_type != "UNKNOWN_PROBE":
            await send_discord_alert(
                attacker_ip=attacker_ip,
                path=full_path,
                attack_type=attack_type
            )

    # Step 4: Apply Adaptive Socket Tarpit on Hostile Payloads
    is_attack = attack_type in ["SQL_INJECTION", "SECRET_PROBE", "PATH_TRAVERSAL"]
    if is_attack and ENABLE_TARPIT:
        print(f"   ⏳ [TARPIT ACTIVE] Slow-streaming {len(body.splitlines())} lines to exhaust {attacker_ip}...")
        return StreamingResponse(
            slow_stream_sink(body, delay_seconds=TARPIT_DELAY_SECONDS),
            status_code=status_code,
            media_type=headers.get("Content-Type", "text/plain"),
            headers=headers
        )

    # Standard Deception Response
    return Response(
        content=body,
        status_code=status_code,
        media_type=headers.get("Content-Type", "application/json"),
        headers=headers
    )
