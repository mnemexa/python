"""Base client — config resolution and validation.

Both `Client` and `AsyncClient` derive from `_BizXBaseClient` for the
shared config layer (api_key, base_url, timeout, max_retries). Precedence
is explicit constructor arg > env var > default; the Mnemexa-prefixed env
vars are checked first, with the legacy BizX-prefixed ones as a fallback.
"""

from __future__ import annotations

import os
from typing import Optional

from mnemexa._errors import AuthenticationError

_DEFAULT_BASE_URL = "https://api.mnemexa.com"
_DEFAULT_TIMEOUT = 30.0
_DEFAULT_MAX_RETRIES = 2


def _resolve_api_key(explicit: Optional[str]) -> str:
    if explicit is not None:
        return explicit
    for env_var in ("MNEMEXA_API_KEY", "BIZX_API_KEY"):
        value = os.environ.get(env_var)
        if value:
            return value
    raise AuthenticationError(
        "No API key configured. Pass api_key= to the client constructor "
        "or set MNEMEXA_API_KEY in the environment."
    )


def _resolve_base_url(explicit: Optional[str]) -> str:
    if explicit is not None:
        return explicit
    for env_var in ("MNEMEXA_BASE_URL", "BIZX_BASE_URL"):
        value = os.environ.get(env_var)
        if value:
            return value
    return _DEFAULT_BASE_URL


class _BizXBaseClient:
    """Configuration container shared by sync and async public clients."""

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = _DEFAULT_TIMEOUT,
        max_retries: int = _DEFAULT_MAX_RETRIES,
    ) -> None:
        self._api_key = _resolve_api_key(api_key)
        self._base_url = _resolve_base_url(base_url)
        if timeout <= 0:
            raise ValueError(f"timeout must be positive, got {timeout}")
        if max_retries < 0:
            raise ValueError(f"max_retries must be >= 0, got {max_retries}")
        self._timeout = timeout
        self._max_retries = max_retries

    @property
    def base_url(self) -> str:
        """The resolved base URL for API requests."""
        return self._base_url

    @property
    def timeout(self) -> float:
        """The per-request timeout, in seconds."""
        return self._timeout

    @property
    def max_retries(self) -> int:
        """Maximum number of retry attempts after the initial request."""
        return self._max_retries
