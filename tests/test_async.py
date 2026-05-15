"""Async client parity — same endpoints, same response types."""

from __future__ import annotations

import httpx
import respx

import mnemexa
from tests.conftest import API_KEY, BASE_URL


@respx.mock
async def test_async_memory_store() -> None:
    respx.post(f"{BASE_URL}/v1/memory/store").mock(
        return_value=httpx.Response(
            200,
            json={
                "status": "ok", "memory_id": 99, "workspace_id": 1,
                "dedup": {"action": "stored_new"}, "importance": 2,
            },
        )
    )
    async with mnemexa.AsyncClient(api_key=API_KEY, base_url=BASE_URL) as client:
        response = await client.memory.store(text="async write")
    assert response.memory_id == 99


@respx.mock
async def test_async_memory_retrieve() -> None:
    respx.post(f"{BASE_URL}/v1/memory/retrieve").mock(
        return_value=httpx.Response(200, json={"memories": []})
    )
    async with mnemexa.AsyncClient(api_key=API_KEY, base_url=BASE_URL) as client:
        response = await client.memory.retrieve(query="x")
    assert response.memories == []


@respx.mock
async def test_async_optimize_health() -> None:
    respx.get(f"{BASE_URL}/v1/optimize/health").mock(
        return_value=httpx.Response(
            200,
            json={
                "workspace_id": 1, "quality_score": 100,
                "signals": {
                    "total_memories": 0, "stale_count": 0, "stale_rate": 0.0,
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
        )
    )
    async with mnemexa.AsyncClient(api_key=API_KEY, base_url=BASE_URL) as client:
        response = await client.optimize.health()
    assert response.quality_score == 100


@respx.mock
async def test_async_status() -> None:
    respx.get(f"{BASE_URL}/v1/status").mock(
        return_value=httpx.Response(
            200,
            json={
                "workspace_id": 1,
                "workspace_name": "Acme",
                "workspace_status": "active",
                "plan_name": "Free",
                "billing_cycle": "monthly",
                "api_key_id": 7,
                "api_key_prefix": "mnx_ws_ab12345",
                "healthy": True,
                "server_time": "2026-05-15T12:00:00Z",
            },
        )
    )
    async with mnemexa.AsyncClient(api_key=API_KEY, base_url=BASE_URL) as client:
        response = await client.status()
    assert response.workspace_id == 1
    assert response.workspace_status == "active"
    assert response.api_key_prefix.startswith("mnx_ws_")
