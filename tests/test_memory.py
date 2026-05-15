"""Sync `client.memory.*` behaviour against respx-mocked transport."""

from __future__ import annotations

import httpx
import pytest
import respx

import mnemexa
from tests.conftest import API_KEY, BASE_URL


@respx.mock
def test_store_returns_typed_response() -> None:
    respx.post(f"{BASE_URL}/v1/memory/store").mock(
        return_value=httpx.Response(
            200,
            json={
                "status": "ok",
                "memory_id": 42,
                "workspace_id": 1,
                "dedup": {"action": "stored_new", "existing_id": None},
                "importance": 2,
                "categories": ["preferences"],
                "temporal": {"type": "FACT"},
            },
        )
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.memory.store(text="The user likes dark mode.")
    assert response.memory_id == 42
    assert response.workspace_id == 1
    assert response.dedup.action == "stored_new"
    assert response.categories == ["preferences"]
    assert response.temporal is not None and response.temporal.type == "FACT"


@respx.mock
def test_store_sends_text_key_not_content() -> None:
    """Regression guard: the MCP adapter previously sent `content`; backend wants `text`."""
    route = respx.post(f"{BASE_URL}/v1/memory/store").mock(
        return_value=httpx.Response(
            200,
            json={
                "status": "ok", "memory_id": 1, "workspace_id": 1,
                "dedup": {"action": "stored_new"}, "importance": 1,
            },
        )
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        client.memory.store(text="hello", meta={"source": "test"})

    sent = route.calls[0].request.read()
    import json as _json
    body = _json.loads(sent)
    assert body == {"text": "hello", "meta": {"source": "test"}}


@respx.mock
def test_retrieve_returns_typed_memories() -> None:
    respx.post(f"{BASE_URL}/v1/memory/retrieve").mock(
        return_value=httpx.Response(
            200,
            json={
                "memories": [
                    {
                        "id": 1, "text": "The user's name is Maya.",
                        "score": 0.91, "similarity": 0.88, "importance": 3,
                        "meta": {"category": "user"},
                    },
                    {
                        "id": 2, "text": "Their team uses Postgres.",
                        "score": 0.74, "similarity": 0.71, "importance": 2,
                        "meta": {},
                    },
                ]
            },
        )
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        response = client.memory.retrieve(query="who is the user?", top_k=2)
    assert len(response.memories) == 2
    assert response.memories[0].id == 1
    assert response.memories[0].score == pytest.approx(0.91)


def test_store_rejects_empty_text() -> None:
    from pydantic import ValidationError as PydanticValidationError
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        with pytest.raises(PydanticValidationError):
            client.memory.store(text="")


def test_retrieve_rejects_invalid_top_k() -> None:
    from pydantic import ValidationError as PydanticValidationError
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        with pytest.raises(PydanticValidationError):
            client.memory.retrieve(query="x", top_k=100)
