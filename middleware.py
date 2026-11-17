"""AXION 1-Line Drop-in Application Middleware.

Allows any existing FastAPI, Starlette, or ASGI Python web application
to deploy AXION active deception with ZERO infrastructure or DNS changes.
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, StreamingResponse
from typing import Optional, Dict

from classifier import classify_request
from illusion import generate_ai_illusion
from canary import init_canary_db
from tarpit import slow_stream_sink
from notifier import send_discord_alert
from config import ENABLE_TARPIT, TARPIT_DELAY_SECONDS


class AxionShield(BaseHTTPMiddleware):
    """
    Drop-in middleware for existing FastAPI / Starlette applications.

    Usage in your existing app:
        from axion.middleware import AxionShield
        app.add_middleware(AxionShield, alert_webhook="https://discord.com/api/webhooks/...")
    """

    def __init__(
        self,
        app,
        alert_webhook: Optional[str] = None,
        enable_tarpit: bool = ENABLE_TARPIT,
        tarpit_delay: float = TARPIT_DELAY_SECONDS
    ):
        super().__init__(app)
        self.alert_webhook = alert_webhook
        self.enable_tarpit = enable_tarpit
        self.tarpit_delay = tarpit_delay
        init_canary_db()

    async def dispatch(self, request: Request, call_next):
        path = request.url.path.lstrip("/")
        query = str(request.query_params)
        attacker_ip = request.client.host if request.client else "unknown"

        # Step 1: Classify intent
        attack_type = classify_request(path, query)

        # Step 2: If it's a known attack or sensitive probe, INTERCEPT IT!
        if attack_type in ["SQL_INJECTION", "SECRET_PROBE", "PATH_TRAVERSAL"]:
            print(f"\n🚨 [AXION SHIELD INTERCEPT] IP: {attacker_ip} blocked from reaching real application!")
            print(f"   └── Path: /{path} | Type: {attack_type}")

            # Synthesize deceptive illusion with Canary Honeytokens
            status_code, headers, body = await generate_ai_illusion(
                method=request.method,
                path=path,
                query=query,
                attacker_ip=attacker_ip
            )

            # Fire real-time alert asynchronously
            if self.alert_webhook:
                await send_discord_alert(
                    attacker_ip=attacker_ip,
                    path=path,
                    attack_type=attack_type,
                    webhook_url=self.alert_webhook
                )

            # Tarpit the scanner
            if self.enable_tarpit:
                return StreamingResponse(
                    slow_stream_sink(body, delay_seconds=self.tarpit_delay),
                    status_code=status_code,
                    media_type=headers.get("Content-Type", "text/plain"),
                    headers=headers
                )

            return Response(content=body, status_code=status_code, headers=headers)

        # Step 3: Normal customer traffic passes straight to the real application!
        return await call_next(request)
