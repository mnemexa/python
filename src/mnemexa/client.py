"""Public synchronous client."""

from __future__ import annotations

from types import TracebackType
from typing import Optional

from mnemexa._client import _BizXBaseClient
from mnemexa._transport import _BizXTransport
from mnemexa.resources.memory import Memory
from mnemexa.resources.optimize import Optimize
from mnemexa.types.status import StatusResponse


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
        self.optimize = Optimize(self._transport)

    def status(self) -> StatusResponse:
        """Return workspace identity for the calling API key.

        Lightweight diagnostic — verifies the API key resolves to a workspace
        and returns the workspace id/name, current status, plan, and the key
        prefix in use. Suspended and limit_reached workspaces still receive a
        200 response so callers can self-diagnose.
        """
        payload = self._transport.request("GET", "/v1/status")
        return StatusResponse.model_validate(payload)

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
