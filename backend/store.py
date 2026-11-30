import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from .domain import elapsed, now, reconcile, stamp
from .sandbox import DEMO, SCENARIOS, insert_order


class DomainError(Exception):
    def __init__(self, message: str, status: int = 409, code: str | None = None):
        super().__init__(message)
        self.status = status
        self.code = code


def encode(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def uid(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex}"


def one(conn, sql, params=()):
    row = conn.execute(sql, params).fetchone()
    return dict(row) if row is not None else None


def many(conn, sql, params=()):
    return [dict(row) for row in conn.execute(sql, params)]


class Store:
    def __init__(self, path: Path, tolerance: int):
        self.path = path.resolve()
        self.tolerance = tolerance

    @contextmanager
    def tx(self, write=False):
        conn = sqlite3.connect(self.path, timeout=5)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.tx(write=True) as conn:
            schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
            conn.executescript("BEGIN IMMEDIATE;\n" + schema)
            conn.execute("INSERT OR IGNORE INTO sandbox_state VALUES (1, ?)", (uid("GEN"),))
            if not one(conn, "SELECT id FROM orders LIMIT 1"):
                self.seed_demo(conn)

    def generation(self, conn):
        return one(conn, "SELECT generation FROM sandbox_state WHERE singleton = 1")["generation"]

    def require_generation(self, conn, expected):
        if self.generation(conn) != expected:
            raise DomainError("O sandbox foi restaurado durante a operação. Atualize e tente novamente.", 409)

    def seed_demo(self, conn):
        at = now()
        for index, scenario in enumerate(DEMO, 1):
            insert_order(conn, scenario, at, 8100 + index, self.tolerance, f"PED-{index:04d}")
        self.scan(conn, at)
        self.audit(conn, "sandbox.restaurado", "operador", detail={"orders": len(DEMO)})

    def reset(self):
        with self.tx(write=True) as conn:
            conn.execute("UPDATE sandbox_state SET generation = ? WHERE singleton = 1", (uid("GEN"),))
            conn.execute("DELETE FROM orders")
            conn.execute("DELETE FROM audit")
            self.seed_demo(conn)

    def inject(self, scenario, seed):
        if scenario not in SCENARIOS:
            raise DomainError("Cenário desconhecido.", 422)
        with self.tx(write=True) as conn:
            at = now()
            order_id = insert_order(conn, scenario, at, seed, self.tolerance)
            snapshot = self.snapshot(conn, order_id)
            finding = reconcile(snapshot, self.tolerance, at)
            incident = self.detect(conn, snapshot, finding, at)
            result = {"order_id": order_id, "incident": incident, "finding": finding.export()}
            self.audit(conn, "sandbox.cenario", "operador", order_id, {"scenario": scenario, "seed": seed})
            return result

    def snapshot(self, conn, order_id):
        order = one(conn, "SELECT * FROM orders WHERE id = ?", (order_id,))
        if order is None:
            raise DomainError("Pedido não encontrado.", 404)
        return {
            "order": order,
            "payment": one(conn, "SELECT * FROM payments WHERE order_id = ?", (order_id,)),
            "events": many(conn, "SELECT * FROM events WHERE order_id = ? ORDER BY created_at, id", (order_id,)),
            "attempts": many(conn, """SELECT a.* FROM attempts a JOIN events e ON e.id = a.event_id
                                    WHERE e.order_id = ? ORDER BY a.received_at, a.id""", (order_id,)),
            "destination": one(conn, "SELECT * FROM destinations WHERE order_id = ?", (order_id,)),
        }

    def incident(self, conn, incident_id):
        incident = one(conn, "SELECT * FROM incidents WHERE id = ?", (incident_id,))
        if incident is None:
            raise DomainError("Incidente não encontrado.", 404)
        return incident

    def detect(self, conn, snapshot, finding, at):
        order_id = snapshot["order"]["id"]
        incident = one(conn, "SELECT * FROM incidents WHERE order_id = ?", (order_id,))
        if finding.status not in {"inconsistente", "indeterminado"}:
            return incident
        if incident:
            if incident["status"] == "resolvido":
                conn.execute("""UPDATE incidents SET status = 'aberto', category = ?, severity = ?,
                                opened_at = ?, resolved_at = NULL WHERE id = ?""",
                             (finding.category, finding.severity, stamp(at), incident["id"]))
                self.audit(conn, "incidente.reaberto", "reconciliacao", order_id, {"incident_id": incident["id"]})
                return self.incident(conn, incident["id"])
            return incident
        incident_id = f"INC-{order_id[4:]}"
        conn.execute("INSERT INTO incidents VALUES (?, ?, ?, ?, 'aberto', ?, NULL)",
                     (incident_id, order_id, finding.category, finding.severity, stamp(at)))
        self.audit(conn, "incidente.detectado", "reconciliacao", order_id, {"incident_id": incident_id})
        return self.incident(conn, incident_id)

    def scan(self, conn, at):
        rows = []
        for order in many(conn, "SELECT id FROM orders ORDER BY created_at DESC, id"):
            snapshot = self.snapshot(conn, order["id"])
            finding = reconcile(snapshot, self.tolerance, at)
            incident = self.detect(conn, snapshot, finding, at)
            rows.append({"order": snapshot["order"], "finding": finding.export(), "incident": incident})
        return rows

    def dashboard(self):
        with self.tx(write=True) as conn:
            at = now()
            rows = self.scan(conn, at)
            incidents = []
            for row in rows:
                incident = row["incident"]
                if incident:
                    end = at if incident["resolved_at"] is None else datetime.fromisoformat(incident["resolved_at"])
                    incidents.append({**incident, "amount_cents": row["order"]["amount_cents"],
                                      "correlation_id": row["order"]["correlation_id"],
                                      "duration_seconds": elapsed(incident["opened_at"], end)})
            active = [item for item in incidents if item["status"] != "resolvido"]
            return {
                "orders": rows,
                "incidents": incidents,
                "metrics": {
                    "orders": len(rows),
                    "events": conn.execute("SELECT COUNT(*) FROM events").fetchone()[0],
                    "consistent": sum(row["finding"]["status"] == "consistente" for row in rows),
                    "active": len(active),
                    "affected": len(active),
                    "gross_cents": sum(item["amount_cents"] for item in active),
                    "executions": conn.execute("SELECT COUNT(*) FROM executions").fetchone()[0],
                    "resolved": len(incidents) - len(active),
                }
            }

    def audit(self, conn, kind, actor, order_id=None, detail=None):
        conn.execute("INSERT INTO audit(kind, actor, order_id, detail, created_at) VALUES (?, ?, ?, ?, ?)",
                     (kind, actor, order_id, encode(detail or {}), stamp()))

    def record_evidence(self, conn, name, order_id, payload):
        evidence_id = uid("EVD")
        created_at = stamp()
        order = one(conn, "SELECT correlation_id FROM orders WHERE id = ?", (order_id,))
        if order is not None:
            conn.execute("INSERT INTO evidence VALUES (?, ?, ?, ?, ?)",
                         (evidence_id, order_id, name, encode(payload), created_at))
        self.audit(conn, f"mcp.{name}", "servidor-mcp", order_id,
                   {"evidence_id": evidence_id if order else None, "error": payload.get("error")})
        return {
            "tool": name, "order_id": order_id, "correlation_id": order["correlation_id"] if order else None,
            "evidence_id": evidence_id if order else None, "created_at": created_at,
            "ok": "error" not in payload, "data": payload,
        }
