"""Sync `client.status()` behaviour."""

from __future__ import annotations

import httpx
import respx

import mnemexa
from tests.conftest import API_KEY, BASE_URL

STATUS_PAYLOAD = {
    "workspace_id": 42,
    "workspace_name": "Acme Production",
    "workspace_status": "active",
    "plan_name": "Growth",
    "billing_cycle": "monthly",
    "api_key_id": 17,
    "api_key_prefix": "mnx_ws_ab12345",
    "healthy": True,
    "server_time": "2026-05-15T12:00:00Z",
}


@respx.mock
def test_status_returns_typed_response() -> None:
    respx.get(f"{BASE_URL}/v1/status").mock(
        return_value=httpx.Response(200, json=STATUS_PAYLOAD)
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.status()
    assert response.workspace_id == 42
    assert response.workspace_name == "Acme Production"
    assert response.workspace_status == "active"
    assert response.plan_name == "Growth"
    assert response.api_key_id == 17
    assert response.api_key_prefix == "mnx_ws_ab12345"
    assert response.healthy is True


@respx.mock
def test_status_tolerates_suspended_workspace() -> None:
    payload = dict(STATUS_PAYLOAD)
    payload["workspace_status"] = "suspended"
    respx.get(f"{BASE_URL}/v1/status").mock(
        return_value=httpx.Response(200, json=payload)
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.status()
    # Suspended workspaces still get 200 — caller inspects workspace_status.
    assert response.workspace_status == "suspended"
    assert response.healthy is True


@respx.mock
def test_status_tolerates_extra_fields() -> None:
    payload = dict(STATUS_PAYLOAD)
    payload["future_field"] = "something_new"
    respx.get(f"{BASE_URL}/v1/status").mock(
        return_value=httpx.Response(200, json=payload)
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.status()
    # Forward compat via `extra="allow"` — should not raise.
    assert response.workspace_id == 42


@respx.mock
def test_status_no_subscription_returns_null_plan() -> None:
    payload = dict(STATUS_PAYLOAD)
    payload["plan_name"] = None
    payload["billing_cycle"] = None
    respx.get(f"{BASE_URL}/v1/status").mock(
        return_value=httpx.Response(200, json=payload)
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.status()
    assert response.plan_name is None
    assert response.billing_cycle is None
