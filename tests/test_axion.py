"""Comprehensive pytest suite verifying all 10 AXION fixes."""

import re
import time
import asyncio
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from cache import ResponseCache
from classifier import score_request, should_intercept
from tarpit import TarpitManager, slow_stream_sink
from notifier import _should_send_alert, _alert_tracker
from canary import init_canary_db, generate_canary_key, trigger_canary_token_async
from middleware import AxionShield
import gateway


def test_cache_lru_and_ttl():
    c = ResponseCache(max_size=2, ttl_seconds=0.2, max_bytes=1024)
    c.set("GET", "a", "", 200, {}, "body_a")
    c.set("GET", "b", "", 200, {}, "body_b")
    # Access 'a' so 'b' becomes LRU
    assert c.get("GET", "a", "") is not None
    # Insert 'c' -> should evict 'b', keeping 'a'
    c.set("GET", "c", "", 200, {}, "body_c")
    assert c.get("GET", "a", "") is not None
    assert c.get("GET", "b", "") is None
    # Wait for TTL expiration
    time.sleep(0.25)
    assert c.get("GET", "a", "") is None


def test_classifier_weighted_scoring_avoids_false_positives():
    # Normal routes with 'admin', 'dashboard', or '--' in slug must NOT trigger interception
    assert should_intercept("blog/my-post--2", "") is False
    assert should_intercept("user/dashboard", "") is False
    assert should_intercept("admin", "") is False

    # Real attacks must score >= threshold
    label, score = score_request("users", "id=1' OR 1=1--")
    assert label == "SQL_INJECTION" and score >= 50
    assert should_intercept(".env", "") is True
    assert should_intercept("..%2F..%2Fetc%2Fpasswd", "") is True


@pytest.mark.asyncio
async def test_tarpit_bounded_concurrency_and_max_hold():
    tm = TarpitManager(per_ip_limit=1, global_limit=2)
    assert tm.acquire("1.2.3.4") is True
    assert tm.acquire("1.2.3.4") is False  # per-IP cap
    assert tm.acquire("5.6.7.8") is True
    assert tm.acquire("9.9.9.9") is False  # global cap
    tm.release("1.2.3.4")
    tm.release("5.6.7.8")

    # Max hold time cap
    t0 = time.monotonic()
    chunks = []
    async for chunk in slow_stream_sink("l1\nl2\nl3\nl4\nl5", delay_seconds=0.5, client_ip="1.2.3.4", max_hold_seconds=0.15):
        chunks.append(chunk)
    elapsed = time.monotonic() - t0
    assert elapsed < 0.8
    assert b"l1" in b"".join(chunks)


def test_notifier_debounce():
    _alert_tracker.clear()
    send1, sup1 = _should_send_alert("10.0.0.1", ".env", window=5.0)
    send2, sup2 = _should_send_alert("10.0.0.1", ".env", window=5.0)
    assert send1 is True and sup1 == 0
    assert send2 is False and sup2 == 1


@pytest.mark.asyncio
async def test_canary_tripwire_lookup(tmp_path):
    db_file = str(tmp_path / "test_tokens.db")
    init_canary_db(db_file)
    token = generate_canary_key("198.51.100.10", ".env", "AWS_KEY", db_path=db_file)
    info = await trigger_canary_token_async(token, "203.0.113.5", db_path=db_file)
    assert info is not None
    assert info["seeded_for_ip"] == "198.51.100.10"
    assert info["triggered_by_ip"] == "203.0.113.5"
    assert info["triggered_count"] == 1


def test_gateway_per_attacker_tokens_and_metrics(monkeypatch):
    # Disable tarpit sleep for fast test
    monkeypatch.setattr(gateway, "ENABLE_TARPIT", False)
    with TestClient(gateway.app) as client:
        r1 = client.get("/.env", headers={"X-Forwarded-For": "198.51.100.1"})
        r2 = client.get("/.env", headers={"X-Forwarded-For": "198.51.100.2"})
        assert r1.status_code == 200 and r2.status_code == 200

        m1 = re.search(r"AWS_ACCESS_KEY_ID=(AKIA[A-F0-9]+)", r1.text)
        m2 = re.search(r"AWS_ACCESS_KEY_ID=(AKIA[A-F0-9]+)", r2.text)
        assert m1 and m2
        assert m1.group(1) != m2.group(1)  # Unique per attacker even on cache hit!

        # Trigger tripwire
        trip = client.get(f"/canary/{m1.group(1)}")
        assert trip.status_code == 401

        # Metrics endpoint
        metrics = client.get("/metrics")
        assert metrics.status_code == 200
        data = metrics.json()
        assert data["canary_triggers"] >= 1
        assert data["cache_hits"] >= 1


def test_middleware_passes_legit_and_blocks_attack():
    app = FastAPI()
    app.add_middleware(AxionShield, enable_tarpit=False)

    @app.get("/user/dashboard")
    def dashboard():
        return {"ok": True}

    with TestClient(app) as client:
        legit = client.get("/user/dashboard")
        assert legit.status_code == 200 and legit.json() == {"ok": True}

        attack = client.get("/.env")
        assert attack.status_code == 200
        assert "AWS_ACCESS_KEY_ID=AKIA" in attack.text
