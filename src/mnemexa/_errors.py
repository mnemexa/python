"""Exception taxonomy for the Mnemexa SDK.

All errors raised by the SDK inherit from `MnemexaError`. Each instance
exposes `status_code`, `request_id`, and `body` when available, so callers
can quote the request ID in support tickets.
"""

from __future__ import annotations

from typing import Any, Optional


class MnemexaError(Exception):
    """Base class for all errors raised by the Mnemexa SDK."""

    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        request_id: Optional[str] = None,
        body: Any = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.request_id = request_id
        self.body = body

    def __str__(self) -> str:
        base = super().__str__()
        parts = [base]
        if self.status_code is not None:
            parts.append(f"status={self.status_code}")
        if self.request_id:
            parts.append(f"request_id={self.request_id}")
        return " ".join(parts)


class AuthenticationError(MnemexaError):
    """401 — API key missing, invalid, or disabled."""


class PermissionError(MnemexaError):  # noqa: A001 — shadowing builtin is deliberate (public re-export under mnemexa.PermissionError)
    """403 — Workspace suspended, account suspended, or insufficient permissions."""


class NotFoundError(MnemexaError):
    """404 — Resource not found."""


class ValidationError(MnemexaError):
    """422 — Backend rejected the request body."""


class RateLimitError(MnemexaError):
    """429 — Rate limit exceeded. Inspect `retry_after` for backoff guidance."""

    def __init__(
        self,
        message: str,
        *,
        retry_after: Optional[float] = None,
        status_code: Optional[int] = None,
        request_id: Optional[str] = None,
        body: Any = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            request_id=request_id,
            body=body,
        )
        self.retry_after = retry_after


class ServiceUnavailableError(MnemexaError):
    """502 / 503 / 504 — Transient backend failure. Retried automatically up to `max_retries`."""


class APIError(MnemexaError):
    """Generic fallback for HTTP errors not mapped to a more specific subclass."""


class SDKError(MnemexaError):
    """Client-side error: network failure, timeout, or misuse of the SDK."""


__all__ = [
    "MnemexaError",
    "AuthenticationError",
    "PermissionError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ServiceUnavailableError",
    "APIError",
    "SDKError",
]
