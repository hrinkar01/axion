"""AXION 1-Line Drop-in Application Middleware.

Allows any existing FastAPI, Starlette, or ASGI Python web application
to deploy AXION active deception with ZERO infrastructure or DNS changes.
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, StreamingResponse
from typing import Optional

from classifier import score_request
from illusion import generate_ai_illusion, inject_canary_tokens
from canary import init_canary_db
from tarpit import slow_stream_sink
from notifier import send_discord_alert
from network import get_client_ip, log_event
from config import ENABLE_TARPIT, TARPIT_DELAY_SECONDS, CLASSIFIER_THRESHOLD


class AxionShield(BaseHTTPMiddleware):
    """
    Drop-in middleware for existing FastAPI / Starlette applications.

    Usage in your existing app:
        from middleware import AxionShield
        app.add_middleware(AxionShield, alert_webhook="https://discord.com/api/webhooks/...")
    """

    def __init__(
        self,
        app,
        alert_webhook: Optional[str] = None,
        enable_tarpit: bool = ENABLE_TARPIT,
        tarpit_delay: float = TARPIT_DELAY_SECONDS,
        threshold: int = CLASSIFIER_THRESHOLD,
    ):
        super().__init__(app)
        self.alert_webhook = alert_webhook
        self.enable_tarpit = enable_tarpit
        self.tarpit_delay = tarpit_delay
        self.threshold = threshold
        init_canary_db()

    async def dispatch(self, request: Request, call_next):
        path = request.url.path.lstrip("/")
        query = str(request.query_params)
        attacker_ip = get_client_ip(request)

        # Step 1: Weighted intent scoring
        attack_type, score = score_request(path, query)

        # Step 2: Intercept only if score meets threshold
        if score >= self.threshold and attack_type in ["SQL_INJECTION", "SECRET_PROBE", "PATH_TRAVERSAL"]:
            template_status, headers, template_body = await generate_ai_illusion(
                method=request.method,
                path=path,
                query=query,
                attacker_ip=attacker_ip,
            )
            body, seeded_tokens = await inject_canary_tokens(template_body, attacker_ip, path)

            log_event(
                "shield_intercept",
                attacker_ip=attacker_ip,
                path=f"/{path}",
                attack_type=attack_type,
                score=score,
                seeded_token_types=list(seeded_tokens.keys()),
            )

            if self.alert_webhook:
                await send_discord_alert(
                    attacker_ip=attacker_ip,
                    path=path,
                    attack_type=attack_type,
                    seeded_tokens=seeded_tokens or None,
                    webhook_url=self.alert_webhook,
                )

            if self.enable_tarpit:
                return StreamingResponse(
                    slow_stream_sink(body, delay_seconds=self.tarpit_delay, client_ip=attacker_ip),
                    status_code=template_status,
                    media_type=headers.get("Content-Type", "text/plain"),
                    headers=headers,
                )

            return Response(content=body, status_code=template_status, headers=headers)

        # Step 3: Normal customer traffic passes straight to the real application
        return await call_next(request)
