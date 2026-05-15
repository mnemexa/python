"""Public synchronous client."""

from __future__ import annotations

from types import TracebackType
from typing import Optional

from mnemexa._client import _BizXBaseClient
from mnemexa._transport import _BizXTransport
from mnemexa.resources.events import Events
from mnemexa.resources.memory import Memory
from mnemexa.resources.optimize import Optimize


class Client(_BizXBaseClient):
    """Synchronous Mnemexa client.

    Example
    -------
    ::

        import mnemexa

        client = mnemexa.Client()  # reads MNEMEXA_API_KEY from env
        response = client.memory.store(text="The customer's name is Maya.")
        print(response.memory_id)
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
        self._transport = _BizXTransport(
            api_key=self._api_key,
            base_url=self._base_url,
            timeout=self._timeout,
            max_retries=self._max_retries,
        )
        self.memory = Memory(self._transport)
        self.events = Events(self._transport)
        self.optimize = Optimize(self._transport)

    def close(self) -> None:
        """Release the underlying HTTP connection pool."""
        self._transport.close()

    def __enter__(self) -> Client:
        return self

    def __exit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_value: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        self.close()
