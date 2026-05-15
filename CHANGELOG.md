# Changelog

All notable changes to the `mnemexa` Python SDK are documented here. This project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] — 2026-05-15

Initial public release.

### Added
- `mnemexa.Client` and `mnemexa.AsyncClient` — sync and async HTTP clients over the Mnemexa REST API
- Resource handles for four endpoints:
  - `client.memory.store(text, meta)` → `POST /v1/memory/store`
  - `client.memory.retrieve(query, top_k, min_score)` → `POST /v1/memory/retrieve`
  - `client.events.ingest(event_type, payload)` → `POST /v1/events/ingest`
  - `client.optimize.health()` → `GET /v1/optimize/health`
- Pydantic v2 response models with `extra="allow"` for forward compatibility
- Typed exception taxonomy: `AuthenticationError`, `PermissionError`, `NotFoundError`, `ValidationError`, `RateLimitError` (with `.retry_after`), `ServiceUnavailableError`, `APIError`, `SDKError`
- Automatic retries with exponential backoff for 502/503/504 and network errors. Never retries 401/403/404/422/429.
- Config precedence: explicit kwarg > `MNEMEXA_API_KEY` / `MNEMEXA_BASE_URL` env > `BIZX_API_KEY` / `BIZX_BASE_URL` legacy env > default
- Context manager support for both sync (`with`) and async (`async with`) clients
- PEP 561 `py.typed` marker for downstream type-checkers
- Python 3.9–3.13 support

## [0.0.1] — 2026-05-15

Placeholder release used to reserve the `mnemexa` package name on PyPI. No functional code. The full SDK ships in `0.1.0`.
