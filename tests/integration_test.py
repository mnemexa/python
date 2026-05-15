"""Manual integration smoke against `api.mnemexa.com`.

Skipped by default — set `MNEMEXA_TEST_API_KEY` and run::

    MNEMEXA_TEST_API_KEY=mnx_... pytest tests/integration_test.py -v

The key must belong to a workspace that allows the four public endpoints.
"""

from __future__ import annotations

import os

import pytest

import mnemexa

API_KEY = os.environ.get("MNEMEXA_TEST_API_KEY")

pytestmark = pytest.mark.skipif(
    not API_KEY,
    reason="Set MNEMEXA_TEST_API_KEY to run integration smoke against api.mnemexa.com",
)


def test_integration_status_store_retrieve_health() -> None:
    with mnemexa.Client(api_key=API_KEY) as client:
        status = client.status()
        assert status.workspace_id > 0
        assert status.healthy is True

        store = client.memory.store(
            text="Mnemexa SDK integration smoke — timestamp marker.",
            meta={"source": "sdk_integration_test"},
        )
        assert store.memory_id > 0

        recall = client.memory.retrieve(query="Mnemexa SDK integration smoke", top_k=3)
        assert len(recall.memories) >= 1

        health = client.optimize.health()
        assert 0 <= health.quality_score <= 100
