"""Sync and async resource classes for `/v1/memory/*`."""

from __future__ import annotations

from typing import Any, Optional

from mnemexa._transport import _BizXAsyncTransport, _BizXTransport
from mnemexa.types.memory import (
    MemoryRetrieveRequest,
    MemoryRetrieveResponse,
    MemoryStoreRequest,
    MemoryStoreResponse,
)


class Memory:
    """Synchronous client for `/v1/memory` — `store` and `retrieve`."""

    def __init__(self, transport: _BizXTransport) -> None:
        self._transport = transport

    def store(
        self,
        *,
        text: str,
        meta: Optional[dict[str, Any]] = None,
    ) -> MemoryStoreResponse:
        """Store a memory in the workspace's intelligent memory pipeline."""
        body = MemoryStoreRequest(text=text, meta=meta or {})
        payload = self._transport.request("POST", "/v1/memory/store", json=body.model_dump())
        return MemoryStoreResponse.model_validate(payload)

    def retrieve(
        self,
        *,
        query: str,
        top_k: int = 5,
        min_score: float = 0.35,
    ) -> MemoryRetrieveResponse:
        """Retrieve relevant memories using semantic + hybrid scoring."""
        body = MemoryRetrieveRequest(query=query, top_k=top_k, min_score=min_score)
        payload = self._transport.request("POST", "/v1/memory/retrieve", json=body.model_dump())
        return MemoryRetrieveResponse.model_validate(payload)


class AsyncMemory:
    """Asynchronous mirror of `Memory`."""

    def __init__(self, transport: _BizXAsyncTransport) -> None:
        self._transport = transport

    async def store(
        self,
        *,
        text: str,
        meta: Optional[dict[str, Any]] = None,
    ) -> MemoryStoreResponse:
        body = MemoryStoreRequest(text=text, meta=meta or {})
        payload = await self._transport.request("POST", "/v1/memory/store", json=body.model_dump())
        return MemoryStoreResponse.model_validate(payload)

    async def retrieve(
        self,
        *,
        query: str,
        top_k: int = 5,
        min_score: float = 0.35,
    ) -> MemoryRetrieveResponse:
        body = MemoryRetrieveRequest(query=query, top_k=top_k, min_score=min_score)
        payload = await self._transport.request("POST", "/v1/memory/retrieve", json=body.model_dump())
        return MemoryRetrieveResponse.model_validate(payload)
