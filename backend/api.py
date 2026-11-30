import asyncio
import json
import logging
import os
import secrets
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path
from time import monotonic

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .openrouter import ENDPOINT
from .agent import ChatProvider, Limits
from .domain import stamp
from .investigation import investigate
from .mcp_client import RECOVERY_TOOLS, connect
from .mcp_server import ApprovalId, IncidentId, PlanId
from .recovery import approve, change_state, fingerprint, latest_approval, load_plan
from .sandbox import SCENARIOS
from .store import DomainError, Store, many, one


ROOT = Path(__file__).resolve().parents[1]


class InvestigationInput(BaseModel):
    question: str = Field(default="Por que o acesso não foi entregue?", min_length=3, max_length=500)


class ExecuteInput(BaseModel):
    approval_id: ApprovalId


class ScenarioInput(BaseModel):
    scenario: str = Field(max_length=40)
    seed: int = Field(default=8100, ge=0, le=2**31-1)


def create_app(store=None, operator_key=None, provider=None, serve_ui=True, limits=None):
    lock = asyncio.Lock()
    investigation_lock = asyncio.Lock()
    llm_requests = deque()

    @asynccontextmanager
    async def lifespan(app):
        store.initialize()
        yield

    load_dotenv(ROOT / ".env")
    limits = limits or Limits.from_env()
    if store is None:
        tolerance = int(os.getenv("ENTREFIO_TOLERANCE_SECONDS", "300"))
        if not 1 <= tolerance <= 86400:
            raise ValueError("ENTREFIO_TOLERANCE_SECONDS deve estar entre 1 e 86400.")
        store = Store(ROOT / os.getenv("ENTREFIO_DB", "data/entrefio.sqlite"), tolerance)
        key, model = os.getenv("LLM_API_KEY"), os.getenv("LLM_MODEL")
        if key and model and os.getenv("ENTREFIO_OFFLINE") != "1":
            provider = ChatProvider(os.getenv("LLM_BASE_URL", ENDPOINT), key, model)
    operator_key = operator_key or os.getenv("ENTREFIO_OPERATOR_KEY", "")
    app = FastAPI(title="Entrefio Sandbox", lifespan=lifespan)

    async def operator(x_operator_key: str = Header(default="", max_length=256)):
        if len(operator_key) < 16 or not secrets.compare_digest(x_operator_key.encode(), operator_key.encode()):
            raise DomainError("Informe a chave local de operação configurada no backend.", 403)

    @app.exception_handler(DomainError)
    async def domain_error(request: Request, exc: DomainError):
        return JSONResponse(status_code=exc.status, content={"detail": str(exc)})

    async def protocol(awaitable, timeout=28):
        try:
            return await asyncio.wait_for(awaitable, timeout=timeout)
        except DomainError:
            raise
        except (OSError, TimeoutError, ExceptionGroup) as exc:
            errors = exc.exceptions if isinstance(exc, ExceptionGroup) else ()
            if len(errors) == 1 and isinstance(errors[0], DomainError):
                raise errors[0] from exc
            logging.getLogger(__name__).warning("Falha em sessão MCP: %s", type(exc).__name__)
            raise DomainError("A sessão MCP não pôde ser concluída. Consulte a auditoria e tente novamente.", 503) from exc

    async def call_tool(name, arguments, generation):
        async with connect(store, private=True, generation=generation) as client:
            answer = await client.call(name, arguments, RECOVERY_TOOLS)
        if not answer["ok"]:
            raise DomainError(answer["data"]["error"], answer["data"]["status"])
        return answer

    @app.get("/api/dashboard")
    def dashboard():
        return store.dashboard()

    @app.get("/api/incidents/{incident_id}")
    def detail(incident_id: IncidentId):
        with store.tx() as conn:
            incident = store.incident(conn, incident_id)
            order_id = incident["order_id"]
            plan = one(conn, "SELECT * FROM plans WHERE incident_id = ? ORDER BY rowid DESC LIMIT 1", (incident_id,))
            approval = latest_approval(conn, incident_id) if plan else None
            report = one(conn, "SELECT payload FROM investigations WHERE incident_id = ? ORDER BY rowid DESC LIMIT 1", (incident_id,))
            investigation = json.loads(report["payload"]) if report else None
            snapshot = store.snapshot(conn, order_id)
            if investigation:
                investigation["snapshot_current"] = (
                    investigation.get("generation") == store.generation(conn)
                    and investigation["snapshot_hash"] == fingerprint(snapshot)
                ) if investigation.get("snapshot_hash") else None
            evidence = {row["id"]: row for row in many(
                conn, "SELECT * FROM evidence WHERE order_id = ? ORDER BY rowid DESC LIMIT 60", (order_id,))}
            for call in investigation["calls"] if investigation else ():
                evidence_id = call["evidence_id"]
                if evidence_id and evidence_id not in evidence:
                    row = one(conn, "SELECT * FROM evidence WHERE id = ? AND order_id = ?", (evidence_id, order_id))
                    if row:
                        evidence[evidence_id] = row
            verification = one(conn, """SELECT payload FROM evidence WHERE order_id = ? AND tool = 'verify_recovery'
                                      ORDER BY rowid DESC LIMIT 1""", (order_id,))
            return {
                "incident": incident, "snapshot": snapshot,
                "plan": {**json.loads(plan["payload"]), "created_at": plan["created_at"]} if plan else None,
                "approved": bool(approval and approval["plan_id"] == plan["id"] and approval["expires_at"] > stamp()),
                "execution": one(conn, "SELECT id, created_at FROM executions WHERE order_id = ?", (order_id,)),
                "verification": json.loads(verification["payload"]) if verification else None,
                "investigation": investigation,
                "evidence": [{**row, "payload": json.loads(row["payload"])} for row in evidence.values()],
            }

    @app.post("/api/incidents/{incident_id}/investigate", dependencies=[Depends(operator)])
    async def investigation(incident_id: IncidentId, body: InvestigationInput):
        if investigation_lock.locked():
            raise DomainError("Já há uma investigação em andamento neste sandbox.", 429)
        async with investigation_lock:
            if provider:
                at = monotonic()
                while llm_requests and llm_requests[0] <= at - 60:
                    llm_requests.popleft()
                if len(llm_requests) >= 3:
                    raise DomainError("Limite local de três investigações com provedor por minuto.", 429)
                llm_requests.append(at)
            return await protocol(investigate(store, incident_id, body.question, provider, limits),
                                  timeout=limits.seconds + 28)

    @app.post("/api/incidents/{incident_id}/simulate", dependencies=[Depends(operator)])
    async def simulation(incident_id: IncidentId):
        async with lock:
            with store.tx() as conn:
                incident = store.incident(conn, incident_id)
                generation = store.generation(conn)
            return await protocol(call_tool("simulate_recovery", {"order_id": incident["order_id"], "incident_id": incident_id}, generation))

    @app.post("/api/plans/{plan_id}/approve", dependencies=[Depends(operator)])
    async def approval(plan_id: PlanId):
        async with lock:
            return approve(store, plan_id)

    @app.post("/api/plans/{plan_id}/execute", dependencies=[Depends(operator)])
    async def execution(plan_id: PlanId, body: ExecuteInput):
        async with lock:
            with store.tx() as conn:
                plan = load_plan(conn, plan_id)
                generation = store.generation(conn)
            args = {"order_id": plan["order_id"], "plan_id": plan_id, "approval_id": body.approval_id}
            return await protocol(call_tool("execute_recovery", args, generation))

    @app.post("/api/incidents/{incident_id}/verify", dependencies=[Depends(operator)])
    async def verification(incident_id: IncidentId):
        async with lock:
            with store.tx() as conn:
                incident = store.incident(conn, incident_id)
                generation = store.generation(conn)
            return await protocol(call_tool("verify_recovery", {"order_id": incident["order_id"], "incident_id": incident_id}, generation))

    @app.post("/api/incidents/{incident_id}/change-state", dependencies=[Depends(operator)])
    async def stale(incident_id: IncidentId):
        async with lock:
            change_state(store, incident_id)
            return {"ok": True}

    @app.get("/api/audit")
    def audit():
        with store.tx() as conn:
            records = many(conn, "SELECT * FROM audit ORDER BY seq DESC LIMIT 150")
        events = []
        for row in records:
            detail = json.loads(row["detail"])
            # Avoid returning the proof of approval in the unauthenticated audit feed.
            if row["kind"] == "recuperacao.aprovada":
                detail.pop("id", None)
            detail.pop("approval_id", None)
            events.append({**row, "detail": detail})
        return events

    @app.get("/api/lab")
    def lab():
        with store.tx() as conn:
            runs = many(conn, """SELECT order_id, detail, created_at FROM audit
                               WHERE kind = 'sandbox.cenario' ORDER BY seq DESC LIMIT 20""")
        return {"scenarios": SCENARIOS, "mode": "Agentivo com LLM" if provider else "Determinístico offline",
                "runs": [{**row, **json.loads(row["detail"])} for row in runs]}

    @app.get("/api/lab/evaluation")
    def evaluation():
        path = ROOT / "results" / "evaluation-summary.json"
        if not path.is_file():
            path = ROOT / "results" / "evaluation.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None

    @app.post("/api/lab/scenarios", dependencies=[Depends(operator)])
    async def inject(body: ScenarioInput):
        async with lock:
            return store.inject(body.scenario, body.seed)

    @app.post("/api/lab/reset", dependencies=[Depends(operator)])
    async def reset():
        async with lock:
            store.reset()
            return {"ok": True}

    if serve_ui and (ROOT / "frontend/dist/index.html").is_file():
        app.mount("/", StaticFiles(directory=ROOT / "frontend/dist", html=True), name="frontend")
    return app


app = create_app()
