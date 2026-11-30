import asyncio
import json

import httpx

from backend.agent import ChatProvider
from backend.investigation import investigate


def test_ollama_uses_local_schema_without_auth_and_rejects_invalid_json(store):
    requests = []

    def respond(request):
        requests.append(request)
        payload = json.loads(request.content)
        assert "authorization" not in request.headers
        assert payload["response_format"]["type"] == "json_schema" and payload["max_tokens"] == 1200
        return httpx.Response(200, json={"model": "gemma3:4b", "choices": [{"message": {"content": "invalid"}}]})

    provider = ChatProvider("http://127.0.0.1:11434/v1", "", "gemma3:4b", httpx.MockTransport(respond))
    report = asyncio.run(investigate(store, "INC-0001", "Podemos aprovar por mensagem?", provider))
    assert len(requests) == 1 and report["mode"] == "determinístico offline"
    assert report["decisions"][0]["reason"] == "ValidationError"
    with store.tx() as conn:
        assert conn.execute("SELECT count(*) FROM approvals").fetchone()[0] == 0


def test_mock_http_adapter_selects_follow_up_after_observation_then_finishes(store):
    turns = []

    def respond(request):
        assert request.url.path == "/v1/chat/completions"
        payload = json.loads(request.content)
        assert payload["response_format"] == {"type": "json_object"}
        data = json.loads(payload["messages"][1]["content"])
        turns.append(data)
        assert all(name.startswith("get_") or name == "estimate_impact" for name in data["tools"])
        obs = {entry["key"]: entry for entry in data["observations"]}
        args = {"order_id": data["scope"]["order_id"]}
        if "delivery_status" not in obs:
            action = {"action": "tool", "name": "get_delivery_events", "arguments": args}
        elif "access_state" not in obs and obs["delivery_status"]["value"] == "accepted":
            action = {"action": "tool", "name": "get_destination_state", "arguments": args}
        else:
            action = {"action": "finish", "insufficient": False, "citations": [
                {"key": key, "evidence_id": obs[key]["evidence_ids"][0]} for key in ("delivery_status", "access_state")]}
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps({"decision": action})}}],
                                         "usage": {"prompt_tokens": 12, "completion_tokens": 4}})

    provider = ChatProvider("https://mock.invalid/v1", "test-key", "mock-http", httpx.MockTransport(respond))
    result = asyncio.run(investigate(store, "INC-0001", "Compare webhook e acesso.", provider))
    assert result["mode"] == "agentivo com LLM"
    assert [call["tool"] for call in result["calls"]] == ["reconcile_transaction", "get_delivery_events", "get_destination_state"]
    assert [item["value"] for item in result["answer"]] == ["accepted", "absent"]
    assert "Pedido e pagamento" in result["not_consulted"]
    assert result["token_usage"] == {"input": 36, "output": 12, "measured_responses": 3}
    assert len(turns) == 3
