import json
import subprocess
import sys
from pathlib import Path
from queue import Queue
from tempfile import TemporaryDirectory
from threading import Thread

from jsonschema import Draft202012Validator

from backend.store import Store


def probe(path):
    store = Store(path, 300)
    store.initialize()
    down = store.inject("tool_down", 440)["order_id"]
    messages = Queue()
    trace = []
    command = [sys.executable, "-m", "backend.mcp_server", "--db", str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          encoding="utf-8") as process:
        def read():
            for line in process.stdout:
                messages.put(json.loads(line))
            messages.put(None)

        reader = Thread(target=read, daemon=True)
        reader.start()

        def send(method, params=None, request_id=None):
            request = {"jsonrpc": "2.0", "method": method}
            if params is not None:
                request["params"] = params
            if request_id is not None:
                request["id"] = request_id
            process.stdin.write(json.dumps(request) + "\n")
            process.stdin.flush()
            response = messages.get(timeout=7) if request_id is not None else None
            if request_id is not None and (not response or response.get("id") != request_id):
                raise RuntimeError("Resposta MCP não correlacionada ao pedido.")
            trace.append({"request": request, "response": response})
            return response.get("result", {}) if response else None

        try:
            session = send("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                          "clientInfo": {"name": "Entrefio raw probe", "version": "1"}}, 1)
            send("notifications/initialized")
            tools = send("tools/list", request_id=2)["tools"]
            contracts = {item["name"]: item for item in tools}
            expected = {"get_order_state", "get_delivery_events", "get_destination_state", "reconcile_transaction",
                        "estimate_impact", "simulate_recovery", "execute_recovery", "verify_recovery"}
            if contracts.keys() != expected:
                raise RuntimeError("Inventário MCP divergente.")
            for item in tools:
                Draft202012Validator.check_schema(item["inputSchema"])
                Draft202012Validator.check_schema(item["outputSchema"])
            positive = send("tools/call", {"name": "reconcile_transaction", "arguments": {"order_id": "PED-0001"}}, 3)
            positive = positive["structuredContent"]
            Draft202012Validator(contracts["reconcile_transaction"]["outputSchema"]).validate(positive)
            invalid = send("tools/call", {"name": "get_order_state", "arguments": {"order_id": "inválido"}}, 4)
            unknown = send("tools/call", {"name": "unavailable", "arguments": {}}, 5)
            unavailable = send("tools/call", {"name": "get_destination_state", "arguments": {"order_id": down}}, 6)
            checks = {"initialized": session.get("protocolVersion") == "2025-11-25",
                      "schemas_valid": len(contracts), "structured": positive["ok"] and
                      positive["data"]["category"] == "recebido_sem_processamento",
                      "invalid_rejected": invalid.get("isError", False), "unknown_rejected": unknown.get("isError", False),
                      "domain_failure": unavailable["structuredContent"]["data"]["status"] == 503}
            with store.tx() as conn:
                checks["evidence_persisted"] = bool(conn.execute("SELECT 1 FROM evidence WHERE id = ?",
                                                                 (positive["evidence_id"],)).fetchone())
            process.stdin.close()
            checks["process_exit_code"] = process.wait(timeout=7)
            reader.join(timeout=2)
            if not all(value for key, value in checks.items() if key != "process_exit_code") or checks["process_exit_code"]:
                raise RuntimeError(f"Verificação MCP falhou: {checks}")
            return {"client": "JSON-RPC stdio independente do SDK cliente", "checks": checks, "trace": trace}
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)


def main():
    with TemporaryDirectory() as directory:
        record = probe(Path(directory) / "probe.sqlite")
    path = Path("results/mcp-trace.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Sessão MCP verificada em {path}")


if __name__ == "__main__":
    main()
