"""Pytest fixtures shared across the SDK test suite."""

from __future__ import annotations

import pytest

API_KEY = "mnx_test_unit"
BASE_URL = "https://api.test.local"


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Strip any user env vars so tests see a deterministic config baseline."""
    for var in ("MNEMEXA_API_KEY", "BIZX_API_KEY", "MNEMEXA_BASE_URL", "BIZX_BASE_URL"):
        monkeypatch.delenv(var, raising=False)
