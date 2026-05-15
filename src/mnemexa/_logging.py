"""Logging helpers for the Mnemexa SDK.

The SDK logs to a logger named `mnemexa`. By default no handler is attached,
so the host application's logging configuration is respected. Auth headers
are redacted from every log line — `_redact_headers` is the single source of
truth for that redaction.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping

logger = logging.getLogger("mnemexa")

_REDACTED = "***"
_SENSITIVE_HEADERS = frozenset({"authorization", "x-api-key", "cookie", "set-cookie"})


def _redact_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Return a copy of `headers` with sensitive values replaced by `***`."""
    return {
        key: (_REDACTED if key.lower() in _SENSITIVE_HEADERS else value)
        for key, value in headers.items()
    }


__all__ = ["logger", "_redact_headers"]
