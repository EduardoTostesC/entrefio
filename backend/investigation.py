from time import perf_counter

from .agent import AgentFallback, Limits, Provider, decide
from .domain import stamp
from .mcp_client import READ_TOOLS, connect
from .recovery import fingerprint
from .store import DomainError, encode, one, uid


READ_ORDER = ("get_order_state", "get_delivery_events", "get_destination_state", "estimate_impact")
READ_LABELS = dict(zip(READ_ORDER, ("Pedido e pagamento", "Eventos e tentativas", "Processamento e acesso", "Impacto operacional")))


def add_facts(catalog, name, response):
    data = response["data"]
    evidence_id = response["evidence_id"]
    if not evidence_id:
        return

    def fact(key, value, text):
        catalog[key] = {"key": key, "value": value, "text": text, "evidence_ids": [evidence_id]}

    if name == "reconcile_transaction" and response["ok"]:
        fact("reconciliation", data["category"], data["message"])
    if name == "get_order_state" and response["ok"]:
        payment = data["payment"]
        if payment:
            approved = payment["state"] == "approved"
            fact("payment_state", payment["state"], "Pagamento aprovado." if approved else "Pagamento sem aprovação registrada.")
        else:
            fact("payment_available", False, "Registro de pagamento indisponível.")
    if name == "get_delivery_events" and response["ok"]:
        count = len(data["events"])
        statuses = sorted({attempt["http_status"] for attempt in data["attempts"]})
        outcome = "accepted" if any(200 <= code < 300 for code in statuses) else "http_error" if statuses else "none"
        fact("event_count", count, f"Eventos registrados para o pedido: {count}.")
        fact("delivery_status", outcome, "Códigos HTTP observados: " + ", ".join(map(str, statuses)) + "."
             if statuses else "Nenhuma tentativa de entrega registrada.")
    if name == "get_destination_state":
        dest = data.get("destination") if response["ok"] else None
        if dest is None:
            fact("destination_available", False, "Estado do destino indisponível na consulta.")
        else:
            labels = {"processed": "Processamento concluído.", "failed": "Falha de processamento registrada.",
                      "pending": "Processamento pendente.", "attempted": "Tentativa de concessão registrada."}
            fact("destination_state", dest["processing"], labels.get(dest["processing"], "Estado de processamento não reconhecido."))
            fact("access_state", "granted" if dest["access"] else "absent",
                 "Acesso concedido." if dest["access"] else "Acesso ausente.")
    if name == "estimate_impact" and response["ok"]:
        fact("impact", data, f"{data['operations']} operação em aberto, com valor bruto registrado de {data['gross_cents']} centavos.")


async def investigate(store, incident_id, question, provider: Provider | None, limits=Limits()):
    with store.tx() as conn:
        incident = store.incident(conn, incident_id)
    return await investigate_order(store, incident["order_id"], question, provider, incident_id, limits)


async def investigate_order(store, order_id, question, provider=None, incident_id=None, limits=Limits()):
    started = perf_counter()
    attempts_before = len(getattr(provider, "history", []))
    with store.tx() as conn:
        generation = store.generation(conn)
        snapshot_id = fingerprint(store.snapshot(conn, order_id))
        incident = store.incident(conn, incident_id) if incident_id else None
        if incident and incident["order_id"] != order_id:
            raise DomainError("Incidente e pedido não correspondem.")
    scope = {"order_id": order_id}
    if incident:
        scope["incident_id"] = incident_id
    outputs, catalog = {}, {}
    selected, decisions = [], []
    provider_note, insufficient, effective = None, False, False
    usage_before = getattr(provider, "tokens", {}).copy()

    def observe(name, output):
        outputs[name] = output
        add_facts(catalog, name, output)

    async with connect(store, generation=generation) as client:
        found = await client.call("reconcile_transaction", {"order_id": order_id}, READ_TOOLS, scope)
        if not found["ok"]:
            raise DomainError(found["data"]["error"], found["data"]["status"])
        observe("reconcile_transaction", found)
        if provider:
            try:
                selected, insufficient, decisions = await decide(provider, client, scope, question, catalog, observe, limits)
                effective = True
            except AgentFallback as exc:
                decisions = exc.decisions
                provider_note = str(exc)
        if not effective:
            for name in READ_ORDER:
                if name in outputs or (name == "estimate_impact" and not incident):
                    continue
                args = scope if name == "estimate_impact" else {"order_id": order_id}
                observe(name, await client.call(name, args, READ_TOOLS, scope))
        calls = client.calls

    diagnosis = found["data"]
    missing = [output["data"]["error"] for output in outputs.values() if not output["ok"]]
    if "payment_available" in catalog:
        missing.append("Registro de pagamento.")
    if "destination_available" in catalog and outputs["get_destination_state"]["ok"]:
        missing.append("Registro de processamento e acesso no destino.")
    dest = outputs.get("get_destination_state", {}).get("data", {}).get("destination")
    hypotheses = []
    if dest and dest.get("error_code") == "PROCESSING_FAILED":
        hypotheses.append({"text": "Uma falha interna no processamento pode ter interrompido a concessão do acesso.",
                           "evidence_ids": catalog["destination_state"]["evidence_ids"]})
    impact = catalog.get("impact", {}).get("value")
    can_recover = bool(incident and incident["status"] == "aberto" and not missing
                       and diagnosis["recoverable"] and dest and "payment_state" in catalog and not insufficient)
    not_consulted = [label for name, label in READ_LABELS.items()
                     if name not in outputs and (name != "estimate_impact" or incident)]
    result = {
        "id": uid("INV"), "incident_id": incident_id, "question": question, "created_at": stamp(),
        "snapshot_hash": snapshot_id, "generation": generation,
        "mode": "agentivo com LLM" if effective else "determinístico offline",
        "category": diagnosis["category"], "status": diagnosis["status"], "summary": diagnosis["message"],
        "facts": list(catalog.values()), "hypotheses": hypotheses, "calls": calls, "missing": missing,
        "not_consulted": not_consulted, "insufficient": bool(missing) or insufficient,
        "impact": impact, "recommendation": "Simular o reprocessamento no sandbox." if can_recover else
        "Revisar as evidências e o estado atual antes de intervir.",
        "restrictions": ["A investigação opera com ferramentas de leitura.", "Recuperações exigem aprovação humana."],
        "approval_required": can_recover, "provider_note": provider_note, "decisions": decisions,
        "answer": selected,
    }
    if effective:
        result["model"] = getattr(provider, "actual_model", None) or provider.model
    result["elapsed_ms"] = round((perf_counter() - started) * 1000)
    result["provider_attempts"] = getattr(provider, "history", [])[attempts_before:]
    for step, call in enumerate(calls, 1):
        call["step"] = step
        call["observations"] = [fact["key"] for fact in catalog.values() if call["evidence_id"] in fact["evidence_ids"]]
    usage = getattr(provider, "tokens", {})
    if usage.get("measured_responses", 0) > usage_before.get("measured_responses", 0):
        result["token_usage"] = {key: value - usage_before.get(key, 0) for key, value in usage.items()}

    with store.tx(write=bool(incident)) as conn:
        store.require_generation(conn, generation)
        if snapshot_id != fingerprint(store.snapshot(conn, order_id)):
            raise DomainError("O estado do pedido mudou durante a investigação. Execute uma nova leitura.", 409)
        refs = {ref for claim in result["facts"] + selected + hypotheses for ref in claim["evidence_ids"]}
        evidence = {call["evidence_id"]: call["tool"] for call in calls if call["evidence_id"]}
        for evidence_id in refs:
            tool = evidence.get(evidence_id)
            persisted = one(conn, "SELECT payload FROM evidence WHERE id = ? AND order_id = ? AND tool = ?",
                            (evidence_id, order_id, tool))
            if not persisted or persisted["payload"] != encode(outputs[tool]["data"]):
                raise DomainError("Evidência não confirmada para este pedido.", 409)
        if incident:
            store.incident(conn, incident_id)
            conn.execute("INSERT INTO investigations VALUES (?, ?, ?, ?)",
                         (result["id"], incident_id, encode(result), result["created_at"]))
            store.audit(conn, "investigacao.concluida", "agente", order_id,
                        {"id": result["id"], "mode": result["mode"], "calls": len(calls)})
    return result
