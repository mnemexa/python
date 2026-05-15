"""Sync and async resource classes for `/v1/events/*`."""

from __future__ import annotations

from typing import Any, Optional

from mnemexa._transport import _BizXAsyncTransport, _BizXTransport
from mnemexa.types.events import EventIngestRequest, EventIngestResponse


class Events:
    """Synchronous client for `/v1/events` — `ingest`."""

    def __init__(self, transport: _BizXTransport) -> None:
        self._transport = transport

    def ingest(
        self,
        *,
        event_type: str,
        payload: Optional[dict[str, Any]] = None,
    ) -> EventIngestResponse:
        """Ingest a structured event for external relay."""
        body = EventIngestRequest(event_type=event_type, payload=payload or {})
        response = self._transport.request("POST", "/v1/events/ingest", json=body.model_dump())
        return EventIngestResponse.model_validate(response)


class AsyncEvents:
    """Asynchronous mirror of `Events`."""

    def __init__(self, transport: _BizXAsyncTransport) -> None:
        self._transport = transport

    async def ingest(
        self,
        *,
        event_type: str,
        payload: Optional[dict[str, Any]] = None,
    ) -> EventIngestResponse:
        body = EventIngestRequest(event_type=event_type, payload=payload or {})
        response = await self._transport.request("POST", "/v1/events/ingest", json=body.model_dump())
        return EventIngestResponse.model_validate(response)
