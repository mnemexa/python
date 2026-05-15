"""Sync `client.optimize.health` behaviour."""

from __future__ import annotations

import httpx
import respx

import mnemexa
from tests.conftest import API_KEY, BASE_URL

HEALTH_PAYLOAD = {
    "workspace_id": 1,
    "quality_score": 87,
    "signals": {
        "total_memories": 24, "stale_count": 2, "stale_rate": 0.0833,
        "never_retrieved_count": 1, "never_retrieved_rate": 0.0417,
        "duplicate_count": 0, "duplicate_rate": 0.0,
        "overlong_count": 0, "overlong_rate": 0.0,
        "optimized_count": 3, "optimized_rate": 0.125,
    },
    "open_recommendations": 1,
    "last_run_at": "2026-05-15 06:00:00+00:00",
    "top_issue_types": [{"type": "STALE", "count": 2}],
    "window_days": 30,
}


@respx.mock
def test_optimize_health_returns_typed_response() -> None:
    respx.get(f"{BASE_URL}/v1/optimize/health").mock(
        return_value=httpx.Response(200, json=HEALTH_PAYLOAD)
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.optimize.health()
    assert response.workspace_id == 1
    assert response.quality_score == 87
    assert response.signals.total_memories == 24
    assert response.signals.stale_count == 2
    assert response.top_issue_types[0].type == "STALE"


@respx.mock
def test_optimize_health_tolerates_extra_fields() -> None:
    payload = dict(HEALTH_PAYLOAD)
    payload["future_field"] = "something_new"
    respx.get(f"{BASE_URL}/v1/optimize/health").mock(
        return_value=httpx.Response(200, json=payload)
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.optimize.health()
    # Forward compat via `extra="allow"` — should not raise
    assert response.quality_score == 87
