"""Retry semantics: backoff, retryable vs terminal statuses, rate-limit handling."""

from __future__ import annotations

import httpx
import pytest
import respx

import mnemexa
from mnemexa._transport import _compute_backoff
from tests.conftest import API_KEY, BASE_URL


@respx.mock
def test_retries_on_503_then_succeeds(monkeypatch: pytest.MonkeyPatch) -> None:
    """A 503 should be retried; the second call's 200 wins."""
    monkeypatch.setattr("mnemexa._transport._compute_backoff", lambda attempt: 0.0)
    route = respx.get(f"{BASE_URL}/v1/optimize/health").mock(
        side_effect=[
            httpx.Response(503, json={"detail": "Service Unavailable"}),
            httpx.Response(
                200,
                json={
                    "workspace_id": 1,
                    "quality_score": 95,
                    "signals": {
                        "total_memories": 1, "stale_count": 0, "stale_rate": 0.0,
                        "never_retrieved_count": 0, "never_retrieved_rate": 0.0,
                        "duplicate_count": 0, "duplicate_rate": 0.0,
                        "overlong_count": 0, "overlong_rate": 0.0,
                        "optimized_count": 0, "optimized_rate": 0.0,
                    },
                    "open_recommendations": 0,
                    "last_run_at": None,
                    "top_issue_types": [],
                    "window_days": 30,
                },
            ),
        ]
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL, max_retries=2) as client:
        response = client.optimize.health()
    assert response.quality_score == 95
    assert route.call_count == 2


@respx.mock
def test_retries_exhausted_raises_service_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("mnemexa._transport._compute_backoff", lambda attempt: 0.0)
    route = respx.get(f"{BASE_URL}/v1/optimize/health").mock(
        return_value=httpx.Response(502, json={"detail": "bad gateway"})
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL, max_retries=2) as client:
        with pytest.raises(mnemexa.ServiceUnavailableError) as exc_info:
            client.optimize.health()
    assert exc_info.value.status_code == 502
    assert route.call_count == 3  # initial + 2 retries


@respx.mock
def test_no_retry_on_401() -> None:
    route = respx.get(f"{BASE_URL}/v1/optimize/health").mock(
        return_value=httpx.Response(401, json={"detail": "Invalid API key"})
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL, max_retries=5) as client:
        with pytest.raises(mnemexa.AuthenticationError):
            client.optimize.health()
    assert route.call_count == 1


@respx.mock
def test_no_retry_on_422() -> None:
    route = respx.post(f"{BASE_URL}/v1/memory/store").mock(
        return_value=httpx.Response(422, json={"detail": "Invalid body"})
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL, max_retries=5) as client:
        with pytest.raises(mnemexa.ValidationError):
            client.memory.store(text="x")
    assert route.call_count == 1


@respx.mock
def test_no_retry_on_429_exposes_retry_after() -> None:
    respx.get(f"{BASE_URL}/v1/optimize/health").mock(
        return_value=httpx.Response(
            429,
            json={"detail": {"error": "rate_limited", "retry_after_seconds": 7}},
            headers={"Retry-After": "7"},
        )
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL, max_retries=5) as client:
        with pytest.raises(mnemexa.RateLimitError) as exc_info:
            client.optimize.health()
    assert exc_info.value.retry_after == 7.0
    assert exc_info.value.status_code == 429


def test_backoff_grows_exponentially() -> None:
    # No jitter for deterministic check: compute_backoff is `base + jitter`,
    # base is `min(8000, 500 * 2^attempt)` ms. Just verify the upper bounds.
    assert _compute_backoff(0) <= 0.55       # 500ms + jitter <= 550ms
    assert _compute_backoff(1) <= 1.05       # 1000ms + jitter
    assert _compute_backoff(2) <= 2.05       # 2000ms + jitter
    assert _compute_backoff(10) <= 8.05      # capped at 8000ms + jitter
