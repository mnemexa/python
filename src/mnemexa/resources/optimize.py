"""Sync and async resource classes for `/v1/optimize/*`."""

from __future__ import annotations

from mnemexa._transport import _BizXAsyncTransport, _BizXTransport
from mnemexa.types.optimize import OptimizeHealthResponse


class Optimize:
    """Synchronous client for `/v1/optimize` — `health`."""

    def __init__(self, transport: _BizXTransport) -> None:
        self._transport = transport

    def health(self) -> OptimizeHealthResponse:
        """Read-only memory health diagnostic for the calling workspace."""
        payload = self._transport.request("GET", "/v1/optimize/health")
        return OptimizeHealthResponse.model_validate(payload)


class AsyncOptimize:
    """Asynchronous mirror of `Optimize`."""

    def __init__(self, transport: _BizXAsyncTransport) -> None:
        self._transport = transport

    async def health(self) -> OptimizeHealthResponse:
        payload = await self._transport.request("GET", "/v1/optimize/health")
        return OptimizeHealthResponse.model_validate(payload)
