"""Config precedence, header construction, and context-manager behaviour."""

from __future__ import annotations

import re

import httpx
import pytest
import respx

import mnemexa
from mnemexa._transport import _build_headers
from mnemexa._version import __version__
from tests.conftest import API_KEY, BASE_URL


def test_api_key_constructor_arg_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MNEMEXA_API_KEY", "env_key")
    client = mnemexa.Client(api_key="explicit_key")
    assert client._api_key == "explicit_key"
    client.close()


def test_api_key_env_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MNEMEXA_API_KEY", "env_key")
    client = mnemexa.Client()
    assert client._api_key == "env_key"
    client.close()


def test_api_key_legacy_env_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BIZX_API_KEY", "legacy_key")
    client = mnemexa.Client()
    assert client._api_key == "legacy_key"
    client.close()


def test_api_key_mnemexa_beats_legacy(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MNEMEXA_API_KEY", "new_key")
    monkeypatch.setenv("BIZX_API_KEY", "legacy_key")
    client = mnemexa.Client()
    assert client._api_key == "new_key"
    client.close()


def test_missing_api_key_raises_at_construction() -> None:
    with pytest.raises(mnemexa.AuthenticationError, match="No API key"):
        mnemexa.Client()


def test_default_base_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MNEMEXA_API_KEY", API_KEY)
    client = mnemexa.Client()
    assert client.base_url == "https://api.mnemexa.com"
    client.close()


def test_base_url_constructor_arg_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MNEMEXA_BASE_URL", "https://env.mnemexa.com")
    client = mnemexa.Client(api_key=API_KEY, base_url="https://explicit.mnemexa.com")
    assert client.base_url == "https://explicit.mnemexa.com"
    client.close()


def test_invalid_timeout_rejected() -> None:
    with pytest.raises(ValueError, match="timeout"):
        mnemexa.Client(api_key=API_KEY, timeout=0)


def test_invalid_max_retries_rejected() -> None:
    with pytest.raises(ValueError, match="max_retries"):
        mnemexa.Client(api_key=API_KEY, max_retries=-1)


def test_headers_contain_required_fields() -> None:
    headers = _build_headers(api_key=API_KEY, request_id="req-fixed")
    assert headers["Authorization"] == f"Bearer {API_KEY}"
    assert headers["Content-Type"] == "application/json"
    assert headers["User-Agent"] == f"Mnemexa-Python-SDK/{__version__}"
    assert headers["X-BizX-Client"] == "python-sdk"
    assert headers["X-BizX-Version"] == __version__
    assert headers["X-BizX-Request-ID"] == "req-fixed"


def test_request_id_is_uuid_when_unspecified() -> None:
    headers = _build_headers(api_key=API_KEY)
    request_id = headers["X-BizX-Request-ID"]
    assert re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", request_id)


def test_context_manager_closes_client() -> None:
    with mnemexa.Client(api_key=API_KEY) as client:
        assert client._transport._http is not None
    # After exit the underlying httpx client is closed; further requests would fail.
    assert client._transport._http.is_closed


@respx.mock
def test_request_sends_expected_headers() -> None:
    route = respx.post(f"{BASE_URL}/v1/memory/store").mock(
        return_value=httpx.Response(
            200,
            json={
                "status": "ok",
                "memory_id": 1,
                "workspace_id": 1,
                "dedup": {"action": "stored_new"},
                "importance": 2,
            },
        )
    )
    with mnemexa.Client(api_key=API_KEY, base_url=BASE_URL) as client:
        client.memory.store(text="hello")

    captured = route.calls[0].request.headers
    assert captured["authorization"] == f"Bearer {API_KEY}"
    assert captured["x-bizx-client"] == "python-sdk"
    assert captured["user-agent"] == f"Mnemexa-Python-SDK/{__version__}"
    assert captured["x-bizx-request-id"]
