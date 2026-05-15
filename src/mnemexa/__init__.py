"""Mnemexa — official Python SDK.

Mnemexa is the Intelligent Memory OS for AI. This package gives Python
applications a typed client over the Mnemexa REST API.

See https://docs.mnemexa.com/python for full documentation.
"""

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
from mnemexa._version import __version__
from mnemexa.async_client import AsyncClient
from mnemexa.client import Client
from mnemexa.types import (
    DedupInfo,
    EventIngestRequest,
    EventIngestResponse,
    MemoryItem,
    MemoryRetrieveRequest,
    MemoryRetrieveResponse,
    MemoryStoreRequest,
    MemoryStoreResponse,
    OptimizeHealthResponse,
    OptimizeHealthSignals,
    OptimizeTopIssue,
    TemporalInfo,
)

__all__ = [
    "APIError",
    "AsyncClient",
    "AuthenticationError",
    "Client",
    "DedupInfo",
    "EventIngestRequest",
    "EventIngestResponse",
    "MemoryItem",
    "MemoryRetrieveRequest",
    "MemoryRetrieveResponse",
    "MemoryStoreRequest",
    "MemoryStoreResponse",
    "MnemexaError",
    "NotFoundError",
    "OptimizeHealthResponse",
    "OptimizeHealthSignals",
    "OptimizeTopIssue",
    "PermissionError",
    "RateLimitError",
    "SDKError",
    "ServiceUnavailableError",
    "TemporalInfo",
    "ValidationError",
    "__version__",
]
