import hashlib
import json
from datetime import datetime, timedelta

from .domain import now, reconcile, stamp
from .store import DomainError, encode, one, uid


ACTION = "reprocessar_evento"

def latest_approval(conn, incident_id):
    return one(conn, """SELECT a.* FROM approvals a JOIN plans p ON p.id = a.plan_id
                       WHERE p.incident_id = ? ORDER BY a.rowid DESC LIMIT 1""", (incident_id,))


def fingerprint(snapshot):
    return hashlib.sha256(encode(snapshot).encode()).hexdigest()


def simulate(store, conn, incident_id, order_id):
    incident = store.incident(conn, incident_id)
    if incident["order_id"] != order_id:
        raise DomainError("O plano deve corresponder ao pedido do incidente.")
    snapshot = store.snapshot(conn, order_id)
    finding = reconcile(snapshot, store.tolerance, now())
    reason = None
    if incident["status"] != "aberto":
        reason = "O incidente precisa estar aberto."
    elif has_execution(conn, order_id):
        reason = "O pedido já recebeu uma recuperação e requer revisão manual."
    elif snapshot["order"]["scenario"] == "tool_down":
        reason = "O serviço do destino está indisponível para validação."
    elif not finding.recoverable:
        reason = finding.message
    eligible = reason is None
    plan = {
        "plan_id": uid("PLN"), "incident_id": incident_id, "order_id": order_id, "action": ACTION,
        "eligible": eligible, "current": snapshot["destination"],
        "expected": {"processing": "processed", "access": 1} if eligible else snapshot["destination"],
        "eligible_orders": [order_id] if eligible else [],
        "blocked_orders": [] if eligible else [{"order_id": order_id, "reason": reason}],
        "duplication_risk": "Limitado a uma execução corretiva e um estado de acesso por pedido.",
        "effects": ["Registrar tentativa de reprocessamento", "Atualizar processamento e acesso"] if eligible else [],
        "conditions": ["Pedido pago e elegível", "Aprovação explícita válida por 10 minutos",
                       "Estados iguais aos da simulação", "Execução exclusiva no sandbox"],
    }
    conn.execute("INSERT INTO plans VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (plan["plan_id"], incident_id, ACTION, fingerprint(snapshot), int(eligible), encode(plan), stamp()))
    return plan


def load_plan(conn, plan_id):
    plan = one(conn, """SELECT p.*, i.order_id, i.status AS incident_status
                       FROM plans p JOIN incidents i ON i.id = p.incident_id WHERE p.id = ?""", (plan_id,))
    if plan is None:
        raise DomainError("Plano não encontrado.", 404)
    return plan


def validate_plan(store, conn, plan):
    snapshot = store.snapshot(conn, plan["order_id"])
    if fingerprint(snapshot) != plan["fingerprint"]:
        raise DomainError("Estado alterado após a simulação. Gere um novo plano.", code="snapshot_changed")
    if (not plan["eligible"] or plan["incident_status"] != "aberto"
            or plan["action"] != ACTION or not reconcile(snapshot, store.tolerance, now()).recoverable):
        raise DomainError("O plano está bloqueado pelas regras de recuperação.")
    if has_execution(conn, plan["order_id"]):
        raise DomainError("O pedido já recebeu uma recuperação e requer revisão manual.")
    return snapshot


def has_execution(conn, order_id):
    return one(conn, "SELECT id FROM executions WHERE order_id = ?", (order_id,))


def approve(store, plan_id):
    with store.tx(write=True) as conn:
        plan = load_plan(conn, plan_id)
        validate_plan(store, conn, plan)
        approval = one(conn, "SELECT * FROM approvals WHERE plan_id = ?", (plan_id,))
        at = now()
        if approval:
            if approval != latest_approval(conn, plan["incident_id"]):
                raise DomainError("A aprovação foi substituída. Gere um novo plano.")
            if datetime.fromisoformat(approval["expires_at"]) <= at:
                raise DomainError("A aprovação expirou. Gere um novo plano.")
            return approval
        approval = {"id": uid("APR"), "plan_id": plan_id, "actor": "operador-local",
                    "created_at": stamp(at), "expires_at": stamp(at + timedelta(minutes=10))}
        conn.execute("INSERT INTO approvals VALUES (?, ?, ?, ?, ?)", tuple(approval.values()))
        store.audit(conn, "recuperacao.aprovada", approval["actor"], plan["order_id"], approval)
        return approval


def execute(store, conn, order_id, plan_id, approval_id):
    plan = load_plan(conn, plan_id)
    approval = one(conn, "SELECT * FROM approvals WHERE id = ? AND plan_id = ?", (approval_id, plan_id))
    if approval is None or plan["order_id"] != order_id:
        raise DomainError("Aprovação vinculada ao plano e ao pedido é obrigatória.", 403)
    if datetime.fromisoformat(approval["expires_at"]) <= now():
        raise DomainError("A aprovação expirou.", 403)
    previous = one(conn, "SELECT * FROM executions WHERE plan_id = ?", (plan_id,))
    if previous:
        previous.pop("approval_id")
        return {"execution": previous, "replayed": True, "status": "já executado"}
    if approval != latest_approval(conn, plan["incident_id"]):
        raise DomainError("A aprovação foi substituída por outra autorização.", 403)
    snapshot = validate_plan(store, conn, plan)

    at = stamp()
    event_id = snapshot["events"][-1]["id"] if snapshot["events"] else uid("EV")
    if not snapshot["events"]:
        conn.execute("INSERT INTO events VALUES (?, ?, 'payment_approved', ?, NULL)", (event_id, order_id, at))
    conn.execute("INSERT INTO attempts VALUES (?, ?, 200, ?)", (uid("AT"), event_id, at))
    if snapshot["order"]["scenario"] == "recovery_failure":
        raise DomainError("Falha controlada após registrar a tentativa. A transação foi revertida.", code="controlled_rollback")
    conn.execute("UPDATE destinations SET processing = 'processed', access = 1, error_code = NULL, updated_at = ? WHERE order_id = ?",
                 (at, order_id))
    execution = {"id": uid("RUN"), "plan_id": plan_id, "approval_id": approval_id,
                 "order_id": order_id, "created_at": at}
    conn.execute("INSERT INTO executions VALUES (?, ?, ?, ?, ?)", tuple(execution.values()))
    conn.execute("UPDATE incidents SET status = 'aguardando_verificacao' WHERE id = ?", (plan["incident_id"],))
    store.audit(conn, "recuperacao.executada", "executor-sandbox", order_id, execution)
    execution.pop("approval_id")
    return {"execution": execution, "replayed": False, "status": "aguardando verificação"}


def verify(store, conn, order_id, incident_id, can_write):
    incident = store.incident(conn, incident_id)
    if incident["order_id"] != order_id:
        raise DomainError("Incidente e pedido não correspondem.")
    snapshot = store.snapshot(conn, order_id)
    finding = reconcile(snapshot, store.tolerance, now())
    confirmed = finding.status == "consistente"
    if can_write and not confirmed:
        store.detect(conn, snapshot, finding, now())
    execution = has_execution(conn, order_id)
    if can_write and confirmed and execution and incident["status"] == "aguardando_verificacao":
        conn.execute("UPDATE incidents SET status = 'resolvido', resolved_at = ? WHERE id = ?", (stamp(), incident_id))
        store.audit(conn, "recuperacao.verificada", "reconciliacao", order_id, {"execution_id": execution["id"]})
    return {"confirmed": confirmed, "finding": finding.export(), "origin": snapshot["payment"],
            "destination": snapshot["destination"], "incident": store.incident(conn, incident_id)}


def change_state(store, incident_id):
    with store.tx(write=True) as conn:
        incident = store.incident(conn, incident_id)
        order_id = incident["order_id"]
        snapshot = store.snapshot(conn, order_id)
        approved = one(conn, "SELECT a.id FROM approvals a JOIN plans p ON a.plan_id = p.id WHERE p.incident_id = ?",
                       (incident_id,))
        if snapshot["order"]["scenario"] != "stale" or not approved or incident["status"] != "aberto":
            raise DomainError("Disponível no cenário de mudança de estado após a aprovação.")
        conn.execute("UPDATE payments SET state = 'pending', updated_at = ? WHERE order_id = ?", (stamp(), order_id))
        store.audit(conn, "sandbox.estado_alterado", "operador-local", order_id, {"payment": "pending"})
