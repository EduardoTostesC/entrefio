import asyncio
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.mcp_client import RECOVERY_TOOLS, connect
from backend.recovery import approve, execute, simulate
from backend.store import DomainError, one


KEY = "local-test-key-replace"
HEADERS = {"X-Operator-Key": KEY}
UNKNOWN_APPROVAL = "APR-" + "0" * 32


@pytest.fixture
def client(store):
    with TestClient(create_app(store, KEY, serve_ui=False)) as instance:
        yield instance


def post(client, path, body=None):
    return client.post(f"/api{path}", headers=HEADERS, json=body)


def state(client, incident="INC-0001"):
    return client.get(f"/api/incidents/{incident}").json()


def plan_for(client, incident="INC-0001"):
    response = post(client, f"/incidents/{incident}/simulate")
    assert response.status_code == 200, response.text
    return response.json()["data"]


def test_vertical_investigation_and_recovery(client):
    assert client.post("/api/incidents/INC-0001/simulate").status_code == 403
    response = post(client, "/incidents/INC-0001/investigate", {"question": "Onde ocorreu a falha?"})
    assert response.status_code == 200, response.text
    assert len(response.json()["calls"]) == 5
    assert all(fact["evidence_ids"] for fact in response.json()["facts"])
    snapshot = state(client)["snapshot"]
    plan = plan_for(client)
    plan_url = "/plans/" + plan["plan_id"]
    assert state(client)["snapshot"] == snapshot
    assert post(client, plan_url + "/execute", {"approval_id": UNKNOWN_APPROVAL}).status_code == 403
    proof = post(client, plan_url + "/approve").json()["id"]
    first = post(client, plan_url + "/execute", {"approval_id": proof})
    assert first.status_code == 200, first.text
    assert state(client)["incident"]["status"] == "aguardando_verificacao"
    second = post(client, plan_url + "/execute", {"approval_id": proof}).json()["data"]
    assert second["execution"]["id"] == first.json()["data"]["execution"]["id"]
    assert second["replayed"]
    assert len(state(client)["snapshot"]["attempts"]) == len(snapshot["attempts"]) + 1
    assert post(client, "/incidents/INC-0001/verify").json()["data"]["confirmed"]
    assert state(client)["incident"]["status"] == "resolvido"
    assert proof not in client.get("/api/audit").text
    assert proof not in client.get("/api/incidents/INC-0001").text


def test_unpaid_order_blocked(client):
    plan = plan_for(client, "INC-0002")
    assert not plan["eligible"] and plan["blocked_orders"]
    assert post(client, "/plans/" + plan["plan_id"] + "/approve").status_code == 409


def test_unavailable_destination_blocks_dry_run(client):
    incident = post(client, "/lab/scenarios", {"scenario": "tool_down"}).json()["incident"]["id"]
    plan = plan_for(client, incident)
    assert not plan["eligible"]
    assert "indisponível" in plan["blocked_orders"][0]["reason"]


def test_verification_keeps_open_incident_when_state_is_inconsistent(client, store):
    plan = plan_for(client)
    path = "/plans/" + plan["plan_id"]
    proof = post(client, path + "/approve").json()["id"]
    assert post(client, path + "/execute", {"approval_id": proof}).status_code == 200
    with store.tx(write=True) as conn:
        conn.execute("UPDATE destinations SET access = 0 WHERE order_id = ?", ("PED-0001",))
    answer = post(client, "/incidents/INC-0001/verify")
    assert not answer.json()["data"]["confirmed"]
    assert state(client)["incident"]["status"] == "aguardando_verificacao"


@pytest.mark.parametrize("scenario", ["stale", "recovery_failure"])
def test_stale_approval_and_partial_failure_do_not_write(client, scenario):
    incident = post(client, "/lab/scenarios", {"scenario": scenario}).json()["incident"]["id"]
    plan = plan_for(client, incident)
    path = "/plans/" + plan["plan_id"]
    approval = post(client, path + "/approve").json()
    if scenario == "stale":
        assert post(client, f"/incidents/{incident}/change-state").status_code == 200
    before = state(client, incident)["snapshot"]
    blocked = post(client, path + "/execute", {"approval_id": approval["id"]})
    assert blocked.status_code == 409
    assert state(client, incident)["snapshot"] == before
    assert not state(client, incident)["execution"]


def test_approval_is_bound_and_public_stdio_cannot_execute(store):
    with store.tx(write=True) as conn:
        first = simulate(store, conn, "INC-0001", "PED-0001")
        second = simulate(store, conn, "INC-0001", "PED-0001")
    approved = approve(store, first["plan_id"])
    with store.tx(write=True) as conn, pytest.raises(DomainError, match="Aprovação vinculada"):
        execute(store, conn, "PED-0001", second["plan_id"], approved["id"])

    async def invoke():
        async with connect(store) as client:
            result = await client.call("execute_recovery", {"order_id": "PED-0001", "plan_id": first["plan_id"],
                                                            "approval_id": approved["id"]}, RECOVERY_TOOLS)
            assert result["data"]["status"] == 403
    asyncio.run(invoke())


def test_parallel_retries_commit_only_one_execution(store):
    with store.tx(write=True) as conn:
        plan = simulate(store, conn, "INC-0001", "PED-0001")
    proof = approve(store, plan["plan_id"])

    def retry():
        with store.tx(write=True) as conn:
            return execute(store, conn, "PED-0001", plan["plan_id"], proof["id"])

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: retry(), range(4)))
    assert len({result["execution"]["id"] for result in results}) == 1
    assert sum(not result["replayed"] for result in results) == 1
    with store.tx() as conn:
        assert one(conn, "SELECT COUNT(*) AS count FROM executions")["count"] == 1
        assert len(store.snapshot(conn, "PED-0001")["attempts"]) == 2


@pytest.mark.parametrize("scenario", ["expired", "superseded", "changed_before_approval"])
def test_changed_expired_or_superseded_approval_preserves_snapshot(client, store, scenario):
    plan = plan_for(client)
    path = "/plans/" + plan["plan_id"]
    if scenario == "changed_before_approval":
        with store.tx(write=True) as conn:
            conn.execute("UPDATE payments SET state = 'pending' WHERE order_id = ?", ("PED-0001",))
        assert post(client, path + "/approve").status_code == 409
    else:
        proof = post(client, path + "/approve").json()["id"]
        if scenario == "expired":
            with store.tx(write=True) as conn:
                conn.execute("UPDATE approvals SET expires_at = '2000-01-01T00:00:00+00:00' WHERE id = ?", (proof,))
        elif scenario == "superseded":
            second = plan_for(client)
            assert post(client, "/plans/" + second["plan_id"] + "/approve").status_code == 200
        snapshot = state(client)["snapshot"]
        assert post(client, path + "/execute", {"approval_id": proof}).status_code == 403
        assert state(client)["snapshot"] == snapshot
    assert not state(client)["execution"]


def test_resolved_incident_reopens_if_the_access_regresses(client, store):
    plan = plan_for(client)
    path = "/plans/" + plan["plan_id"]
    proof = post(client, path + "/approve").json()["id"]
    assert post(client, path + "/execute", {"approval_id": proof}).status_code == 200
    assert post(client, "/incidents/INC-0001/verify").json()["data"]["confirmed"]
    with store.tx(write=True) as conn:
        conn.execute("UPDATE destinations SET access = 0 WHERE order_id = ?", ("PED-0001",))
    assert post(client, "/incidents/INC-0001/verify").json()["data"]["incident"]["status"] == "aberto"
    assert not plan_for(client)["eligible"]
    assert "incidente.reaberto" in client.get("/api/audit").text
