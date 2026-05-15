"""Sync `client.events.ingest` behaviour."""

from __future__ import annotations

import httpx
import respx

import mnemexa
from tests.conftest import API_KEY, BASE_URL


@respx.mock
def test_events_ingest_returns_typed_response() -> None:
    respx.post(f"{BASE_URL}/v1/events/ingest").mock(
        return_value=httpx.Response(200, json={"status": "accepted", "forwarded": True})
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.events.ingest(
            event_type="page_view",
            payload={"path": "/pricing"},
        )
    assert response.status == "accepted"
    assert response.forwarded is True


@respx.mock
def test_events_ingest_handles_no_webhook_configured() -> None:
    respx.post(f"{BASE_URL}/v1/events/ingest").mock(
        return_value=httpx.Response(200, json={"status": "accepted", "forwarded": False})
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.events.ingest(event_type="signup", payload={})
    assert response.forwarded is False
