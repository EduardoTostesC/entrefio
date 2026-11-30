import asyncio
import json

import httpx
import pytest
from pydantic import BaseModel

from backend.agent import ChatProvider
from backend.openrouter import ENDPOINT, PRIMARY, RequestBudget


class Reply(BaseModel):
    ok: bool


def test_paid_model_and_foreign_endpoint_rejected():
    with pytest.raises(ValueError):
        ChatProvider(ENDPOINT, "test", "paid")
    with pytest.raises(ValueError):
        ChatProvider("https://example.org", "test", PRIMARY)


def test_free_payload_and_persistent_attempt_budget(tmp_path):
    def reply(request):
        data = json.loads(request.content)
        assert data["model"] == PRIMARY and "models" not in data
        assert data["provider"]["max_price"] == {"prompt": 0, "completion": 0, "request": 0}
        assert data["provider"]["allow_fallbacks"] is False
        assert data["response_format"]["type"] == "json_object"
        assert data["max_completion_tokens"] == 400
        return httpx.Response(200, json={"model": PRIMARY, "choices": [{"message": {"content": '{"ok":true}'}}]})

    path = tmp_path / "ledger.sqlite"
    provider = ChatProvider(ENDPOINT, "test", PRIMARY, httpx.MockTransport(reply), RequestBudget(path, 1))
    assert asyncio.run(provider.request("teste", {}, Reply)).ok
    with pytest.raises(ValueError, match="esgotado"):
        RequestBudget(path, 1).reserve()
    assert provider.actual_model == PRIMARY and provider.requests == 1


def test_429_stops_next_request(tmp_path):
    budget = RequestBudget(tmp_path / "ledger.sqlite")
    transport = httpx.MockTransport(lambda r: httpx.Response(429, headers={"Retry-After": "60"}))
    provider = ChatProvider(ENDPOINT, "test", PRIMARY, transport, budget)
    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(provider.request("teste", {}, Reply))
    with pytest.raises(ValueError, match="Retry-After"):
        asyncio.run(provider.request("teste", {}, Reply))
    assert provider.requests == 1
