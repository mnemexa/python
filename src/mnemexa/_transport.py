"""HTTP transport for the Mnemexa SDK.

`_BizXTransport` (sync) and `_BizXAsyncTransport` (async) are thin wrappers
around `httpx.Client` / `httpx.AsyncClient`. They:

- Add the standard Mnemexa request headers and a unique `X-BizX-Request-ID` per call
- Map HTTP status codes to the SDK's typed exceptions in `_errors`
- Retry retryable failures (network errors, 502/503/504) with exponential backoff
- Never retry on `401`, `403`, `404`, `422`, `429` — those are caller bugs

Internal class names keep the BizXEngine prefix; the public surface is
`Client` / `AsyncClient` in `client.py` / `async_client.py`.
"""

from __future__ import annotations

import asyncio
import random
import time
import uuid
from collections.abc import Mapping
from typing import Any, Optional

import httpx

from mnemexa._errors import (
    APIError,
    AuthenticationError,
    MnemexaError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    SDKError,
    ServiceUnavailableError,
    ValidationError,
)
from mnemexa._logging import _redact_headers, logger
from mnemexa._version import __version__

_USER_AGENT = f"Mnemexa-Python-SDK/{__version__}"
_RETRYABLE_STATUS = frozenset({502, 503, 504})
_TERMINAL_STATUS = frozenset({401, 403, 404, 422, 429})


def _build_headers(api_key: str, request_id: Optional[str] = None) -> dict[str, str]:
    """Build the standard request headers for a Mnemexa API call."""
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": _USER_AGENT,
        "X-BizX-Client": "python-sdk",
        "X-BizX-Version": __version__,
        "X-BizX-Request-ID": request_id or str(uuid.uuid4()),
    }


def _compute_backoff(attempt: int) -> float:
    """Exponential backoff with jitter, in seconds. Capped at 8s."""
    base_ms: float = min(8000.0, 500.0 * (2 ** attempt))
    jitter_ms = random.uniform(-50.0, 50.0)
    delay_s = (base_ms + jitter_ms) / 1000.0
    return delay_s if delay_s > 0.0 else 0.0


def _map_error(
    status_code: int,
    request_id: Optional[str],
    body: Any,
    retry_after_header: Optional[str] = None,
) -> MnemexaError:
    """Map an HTTP status code + body to a typed SDK exception."""
    message = _extract_error_message(body) or f"HTTP {status_code}"

    if status_code == 401:
        return AuthenticationError(message, status_code=status_code, request_id=request_id, body=body)
    if status_code == 403:
        return PermissionError(message, status_code=status_code, request_id=request_id, body=body)
    if status_code == 404:
        return NotFoundError(message, status_code=status_code, request_id=request_id, body=body)
    if status_code == 422:
        return ValidationError(message, status_code=status_code, request_id=request_id, body=body)
    if status_code == 429:
        retry_after = _parse_retry_after(retry_after_header)
        return RateLimitError(
            message,
            retry_after=retry_after,
            status_code=status_code,
            request_id=request_id,
            body=body,
        )
    if status_code in _RETRYABLE_STATUS:
        return ServiceUnavailableError(message, status_code=status_code, request_id=request_id, body=body)
    return APIError(message, status_code=status_code, request_id=request_id, body=body)


def _extract_error_message(body: Any) -> Optional[str]:
    """Pull a human-readable message out of a JSON error body, if present."""
    if isinstance(body, dict):
        detail = body.get("detail")
        if isinstance(detail, str):
            return detail
        if isinstance(detail, dict):
            for key in ("error", "message", "detail"):
                value = detail.get(key)
                if isinstance(value, str):
                    return value
        for key in ("error", "message"):
            value = body.get(key)
            if isinstance(value, str):
                return value
    return None


def _parse_retry_after(value: Optional[str]) -> Optional[float]:
    """Parse a `Retry-After` header value into seconds (HTTP-date variant not supported)."""
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _parse_body(response: httpx.Response) -> Any:
    """Parse the response body as JSON; fall back to text on failure."""
    try:
        return response.json()
    except ValueError:
        return response.text


class _BizXTransport:
    """Synchronous HTTP transport."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        timeout: float,
        max_retries: int,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._max_retries = max_retries
        self._http = http_client or httpx.Client(timeout=timeout, base_url=self._base_url)
        self._owns_http = http_client is None

    def request(
        self,
        method: str,
        path: str,
        *,
        json: Optional[Mapping[str, Any]] = None,
    ) -> Any:
        last_error: Optional[MnemexaError] = None
        for attempt in range(self._max_retries + 1):
            request_id = str(uuid.uuid4())
            headers = _build_headers(self._api_key, request_id=request_id)
            logger.debug(
                "→ %s %s attempt=%d/%d headers=%s",
                method, path, attempt + 1, self._max_retries + 1, _redact_headers(headers),
            )
            try:
                response = self._http.request(method, path, headers=headers, json=json)
            except httpx.TimeoutException as exc:
                last_error = SDKError(f"Request timed out: {exc}", request_id=request_id)
                if attempt < self._max_retries:
                    time.sleep(_compute_backoff(attempt))
                    continue
                raise last_error from exc
            except httpx.HTTPError as exc:
                last_error = SDKError(f"Network error: {exc}", request_id=request_id)
                if attempt < self._max_retries:
                    time.sleep(_compute_backoff(attempt))
                    continue
                raise last_error from exc

            body = _parse_body(response)
            logger.debug("← %d %s request_id=%s", response.status_code, path, request_id)

            if response.is_success:
                return body

            error = _map_error(
                response.status_code,
                request_id=request_id,
                body=body,
                retry_after_header=response.headers.get("Retry-After"),
            )

            if response.status_code in _TERMINAL_STATUS:
                raise error
            if response.status_code in _RETRYABLE_STATUS and attempt < self._max_retries:
                last_error = error
                time.sleep(_compute_backoff(attempt))
                continue
            raise error

        # Defensive: loop exits only on retry exhaustion.
        assert last_error is not None
        raise last_error

    def close(self) -> None:
        if self._owns_http:
            self._http.close()


class _BizXAsyncTransport:
    """Asynchronous HTTP transport."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        timeout: float,
        max_retries: int,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._max_retries = max_retries
        self._http = http_client or httpx.AsyncClient(timeout=timeout, base_url=self._base_url)
        self._owns_http = http_client is None

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: Optional[Mapping[str, Any]] = None,
    ) -> Any:
        last_error: Optional[MnemexaError] = None
        for attempt in range(self._max_retries + 1):
            request_id = str(uuid.uuid4())
            headers = _build_headers(self._api_key, request_id=request_id)
            logger.debug(
                "→ %s %s attempt=%d/%d headers=%s",
                method, path, attempt + 1, self._max_retries + 1, _redact_headers(headers),
            )
            try:
                response = await self._http.request(method, path, headers=headers, json=json)
            except httpx.TimeoutException as exc:
                last_error = SDKError(f"Request timed out: {exc}", request_id=request_id)
                if attempt < self._max_retries:
                    await asyncio.sleep(_compute_backoff(attempt))
                    continue
                raise last_error from exc
            except httpx.HTTPError as exc:
                last_error = SDKError(f"Network error: {exc}", request_id=request_id)
                if attempt < self._max_retries:
                    await asyncio.sleep(_compute_backoff(attempt))
                    continue
                raise last_error from exc

            body = _parse_body(response)
            logger.debug("← %d %s request_id=%s", response.status_code, path, request_id)

            if response.is_success:
                return body

            error = _map_error(
                response.status_code,
                request_id=request_id,
                body=body,
                retry_after_header=response.headers.get("Retry-After"),
            )

            if response.status_code in _TERMINAL_STATUS:
                raise error
            if response.status_code in _RETRYABLE_STATUS and attempt < self._max_retries:
                last_error = error
                await asyncio.sleep(_compute_backoff(attempt))
                continue
            raise error

        assert last_error is not None
        raise last_error

    async def aclose(self) -> None:
        if self._owns_http:
            await self._http.aclose()
