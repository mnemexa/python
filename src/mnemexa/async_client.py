"""Public asynchronous client."""

from __future__ import annotations

from types import TracebackType
from typing import Optional

from mnemexa._client import _BizXBaseClient
from mnemexa._transport import _BizXAsyncTransport
from mnemexa.resources.events import AsyncEvents
from mnemexa.resources.memory import AsyncMemory
from mnemexa.resources.optimize import AsyncOptimize


class AsyncClient(_BizXBaseClient):
    """Asynchronous Mnemexa client.

    Example
    -------
    ::

        import asyncio
        import mnemexa

        async def main() -> None:
            async with mnemexa.AsyncClient() as client:
                response = await client.memory.store(text="The customer's name is Maya.")
                print(response.memory_id)

        asyncio.run(main())
    """

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 2,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )
        self._transport = _BizXAsyncTransport(
            api_key=self._api_key,
            base_url=self._base_url,
            timeout=self._timeout,
            max_retries=self._max_retries,
        )
        self.memory = AsyncMemory(self._transport)
        self.events = AsyncEvents(self._transport)
        self.optimize = AsyncOptimize(self._transport)

    async def aclose(self) -> None:
        """Release the underlying HTTP connection pool."""
        await self._transport.aclose()

    async def __aenter__(self) -> AsyncClient:
        return self

    async def __aexit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        await self.aclose()
