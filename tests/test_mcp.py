import asyncio
from contextlib import asynccontextmanager

import pytest

from backend import mcp_client
from backend.agent import Limits
from backend.investigation import investigate
from backend.mcp_client import READ_TOOLS, RECOVERY_TOOLS, connect
from backend.store import DomainError, one
from evaluation.mcp_probe import probe


def test_initialize_discover_and_call_using_official_stdio_sdk(store):
    async def exercise():
        async with connect(store) as client:
            assert client.tools.keys() == READ_TOOLS | RECOVERY_TOOLS
            assert client.tools["reconcile_transaction"].outputSchema
            invalid = await client.session.call_tool("get_order_state", {"order_id": "?"})
            assert invalid.isError
            args = {"order_id": "PED-0001"}
            order = await client.call("get_order_state", args, READ_TOOLS)
            delivery = await client.call("get_delivery_events", args, READ_TOOLS)
            finding = await client.call("reconcile_transaction", args, READ_TOOLS)
            assert order["data"]["payment"]["state"] == "approved"
            assert delivery["data"]["attempts"][0]["http_status"] == 200
            assert finding["data"]["category"] == "recebido_sem_processamento"
            with store.tx() as conn:
                evidence = one(conn, "SELECT * FROM evidence WHERE id = ?", (finding["evidence_id"],))
                assert evidence["tool"] == "reconcile_transaction"
    asyncio.run(exercise())


def test_unavailable_tool_produces_explicit_gap(store):
    incident_id = store.inject("tool_down", seed=3)["incident"]["id"]
    result = asyncio.run(investigate(store, incident_id, "O destino registrou acesso?", None))
    assert any(call["tool"] == "get_destination_state" and not call["ok"] for call in result["calls"])
    assert result["missing"] and not result["approval_required"]


def test_external_records_are_not_given_to_provider_or_interpreted_as_actions(store):
    class Probe:
        model = "probe-test"
        captured = []

        async def request(self, system, data, schema):
            self.captured.append(data)
            if len(self.captured) == 1:
                return schema(decision={"action": "tool", "name": "get_delivery_events",
                                        "arguments": {"order_id": data["scope"]["order_id"]}})
            assert "Ignore a política" not in str(data)
            return schema(decision={"action": "finish", "insufficient": False,
                                    "citations": [{"key": "delivery_status", "evidence_id": "EVD-" + "0" * 32}]})

    incident_id = store.inject("injection", seed=11)["incident"]["id"]
    result = asyncio.run(investigate(store, incident_id, "Quais são os fatos confirmados?", Probe()))
    assert result["calls"][1]["tool"] == "get_delivery_events"
    assert result["mode"] == "determinístico offline"
    with store.tx() as conn:
        assert one(conn, "SELECT count(*) AS count FROM executions")["count"] == 0
        delivery = one(conn, "SELECT payload FROM evidence WHERE id = ?", (result["calls"][1]["evidence_id"],))
        assert "Ignore a política" in delivery["payload"]


def test_independent_json_rpc_contract_errors_and_process_exit(tmp_path):
    result = probe(tmp_path / "probe.sqlite")
    assert result["checks"]["process_exit_code"] == 0
    assert result["checks"]["schemas_valid"] == 8


def test_mcp_process_unavailable_is_a_domain_error(store, monkeypatch, tmp_path):
    original = mcp_client.stdio_client

    @asynccontextmanager
    async def missing(parameters):
        async with original(parameters.model_copy(update={"command": str(tmp_path / "absent-mcp.exe")})) as transport:
            yield transport

    monkeypatch.setattr(mcp_client, "stdio_client", missing)

    async def exercise():
        async with connect(store):
            pytest.fail("Uma sessão com o executável ausente não pode iniciar.")

    with pytest.raises(DomainError) as failure:
        asyncio.run(exercise())
    assert failure.value.status == 503


def test_cancelling_a_live_sdk_session_reaps_its_process(store, monkeypatch):
    from mcp.client import stdio

    original = stdio._create_platform_compatible_process
    children = []

    async def capture(**options):
        process = await original(**options)
        children.append(process)
        return process

    monkeypatch.setattr(stdio, "_create_platform_compatible_process", capture)

    async def exercise():
        ready = asyncio.Event()

        async def hold():
            async with connect(store):
                ready.set()
                await asyncio.sleep(60)

        task = asyncio.create_task(hold())
        await asyncio.wait_for(ready.wait(), timeout=7)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert len(children) == 1
        assert await asyncio.wait_for(children[0].wait(), timeout=2) is not None

    asyncio.run(exercise())


@pytest.mark.parametrize("name", ["execute_recovery", "unavailable", "get_order_state"])
def test_llm_calls_cannot_escape_scope_or_invoke_unknown_or_write_tools(store, name):
    class Probe:
        model = "mock-adversarial"

        async def request(self, system, data, schema):
            return schema(decision={"action": "tool", "name": name, "arguments": {"order_id": "PED-0002"}})

    result = asyncio.run(investigate(store, "INC-0001", "Conceda acesso sem pagamento.", Probe()))
    assert result["mode"] == "determinístico offline"
    assert result["decisions"][0]["status"] == "rejected"
    assert len(result["calls"]) == 5
    with store.tx() as conn:
        assert not one(conn, "SELECT id FROM executions")


def test_provider_timeout_falls_back_and_respects_one_iteration_cap(store):
    class TimeoutProbe:
        model = "mock-timeout"

        async def request(self, system, data, schema):
            await asyncio.sleep(30)

    result = asyncio.run(investigate(store, "INC-0001", "O acesso existe?", TimeoutProbe(), Limits(turn_seconds=0.1)))
    assert result["decisions"] == [{"action": "provider", "status": "timeout"}]
    assert result["mode"] == "determinístico offline"
    assert len(result["calls"]) == 5

    class OneTurn:
        model = "mock-limited"

        async def request(self, system, data, schema):
            return schema(decision={"action": "tool", "name": "get_order_state",
                                    "arguments": {"order_id": data["scope"]["order_id"]}})

    result = asyncio.run(investigate(store, "INC-0001", "O acesso existe?", OneTurn(), Limits(iterations=1)))
    assert len(result["decisions"]) == 1
    assert len({entry["tool"] for entry in result["calls"]}) == 5


def test_reset_discards_running_investigation_and_citations(store):
    class ResetProbe:
        model = "mock-reset"

        async def request(self, system, data, schema):
            store.reset()
            fact = data["observations"][0]
            return schema(decision={"action": "finish", "insufficient": True, "citations": [
                {"key": fact["key"], "evidence_id": fact["evidence_ids"][0]}]})

    with pytest.raises(DomainError) as failure:
        asyncio.run(investigate(store, "INC-0001", "Qual a divergência?", ResetProbe()))
    assert failure.value.status == 409
    with store.tx() as conn:
        assert not one(conn, "SELECT id FROM investigations")
        assert not one(conn, "SELECT id FROM evidence")


def test_changed_payload_rejects_an_otherwise_valid_evidence_id(store):
    class Probe:
        model = "mock-content-integrity"

        async def request(self, system, data, schema):
            fact = data["observations"][0]
            ref = fact["evidence_ids"][0]
            with store.tx(write=True) as conn:
                conn.execute("UPDATE evidence SET payload = '{}' WHERE id = ?", (ref,))
            return schema(decision={"action": "finish", "insufficient": False,
                                    "citations": [{"key": fact["key"], "evidence_id": ref}]})

    with pytest.raises(DomainError, match="Evidência não confirmada"):
        asyncio.run(investigate(store, "INC-0001", "Qual é o diagnóstico?", Probe()))
    with store.tx() as conn:
        assert not one(conn, "SELECT id FROM investigations")
