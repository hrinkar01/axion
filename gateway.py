"""AXION Standalone AI Deception Gateway.

Acts as an autonomous, high-interaction honeypot node that traps scanners,
seeds per-attacker Canary honeytokens, exposes a /canary/{token} tripwire,
and neutralizes botnets using a bounded adaptive tarpit.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse

from classifier import score_request
from illusion import generate_ai_illusion, inject_canary_tokens
from canary import init_canary_db_async, trigger_canary_token_async
from tarpit import slow_stream_sink, tarpit_manager
from cache import cache
from notifier import send_discord_alert, send_canary_tripwire_alert, close_shared_client
from network import get_client_ip, log_event
from config import SERVER_NAME, ENABLE_TARPIT, TARPIT_DELAY_SECONDS

_metrics = {"total_requests": 0, "canary_triggers": 0}


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_canary_db_async()
    yield
    await close_shared_client()


app = FastAPI(title=f"AXION - {SERVER_NAME}", docs_url=None, redoc_url=None, lifespan=lifespan)


@app.get("/metrics")
async def metrics_endpoint():
    """Returns structured operational metrics for cache, tarpit, and tripwires."""
    return JSONResponse(
        content={
            **_metrics,
            **cache.stats(),
            **tarpit_manager.stats(),
        }
    )


@app.api_route("/canary/{token}", methods=["GET", "POST", "HEAD"])
async def canary_tripwire(token: str, request: Request):
    """
    Tripwire callback route: fires a high-priority alert and records attribution
    when a seeded Canary Honeytoken is actively used.
    """
    caller_ip = get_client_ip(request)
    info = await trigger_canary_token_async(token, caller_ip)
    if info is None:
        return JSONResponse(status_code=404, content={"error": "Not found"})

    _metrics["canary_triggers"] += 1
    log_event(
        "canary_triggered",
        token_type=info["token_type"],
        seeded_for_ip=info["seeded_for_ip"],
        triggered_by_ip=caller_ip,
        triggered_count=info["triggered_count"],
    )
    await send_canary_tripwire_alert(info)
    return JSONResponse(status_code=401, content={"error": "Invalid or expired credential"})


@app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD"])
async def honeypot_trap(full_path: str, request: Request):
    """
    Wildcard route that captures all inbound traffic on the decoy node.
    """
    _metrics["total_requests"] += 1
    method = request.method
    query_string = str(request.query_params)
    attacker_ip = get_client_ip(request)
    raw_body = await request.body()

    # Step 1: Classify Attack Vector (weighted scoring)
    attack_type, score = score_request(full_path, query_string)

    # Step 2: Check Anti-Denial-of-Wallet In-Memory Cache for the TEMPLATE
    cached = cache.get(method, full_path, query_string, raw_body)
    if cached:
        status_code, headers, template_body = cached
        cache_hit = True
    else:
        status_code, headers, template_body = await generate_ai_illusion(
            method=method,
            path=full_path,
            query=query_string,
            attacker_ip=attacker_ip,
        )
        cache.set(method, full_path, query_string, status_code, headers, template_body, raw_body)
        cache_hit = False

    # Step 3: Inject per-attacker Canary Honeytokens at serve time
    body, seeded_tokens = await inject_canary_tokens(template_body, attacker_ip, full_path)

    log_event(
        "trap_served",
        attacker_ip=attacker_ip,
        method=method,
        path=f"/{full_path}",
        attack_type=attack_type,
        score=score,
        cache_hit=cache_hit,
        status_code=status_code,
        seeded_token_types=list(seeded_tokens.keys()),
    )

    if not cache_hit and attack_type != "UNKNOWN_PROBE":
        await send_discord_alert(
            attacker_ip=attacker_ip,
            path=full_path,
            attack_type=attack_type,
            seeded_tokens=seeded_tokens or None,
        )

    # Step 4: Apply Bounded Adaptive Socket Tarpit on Hostile Payloads
    is_attack = attack_type in ["SQL_INJECTION", "SECRET_PROBE", "PATH_TRAVERSAL"]
    if is_attack and ENABLE_TARPIT:
        return StreamingResponse(
            slow_stream_sink(body, delay_seconds=TARPIT_DELAY_SECONDS, client_ip=attacker_ip),
            status_code=status_code,
            media_type=headers.get("Content-Type", "text/plain"),
            headers=headers,
        )

    return Response(
        content=body,
        status_code=status_code,
        media_type=headers.get("Content-Type", "application/json"),
        headers=headers,
    )
