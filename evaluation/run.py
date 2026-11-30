import argparse
import asyncio
import json
import os
import platform
from decimal import Decimal, InvalidOperation
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, perf_counter_ns

import httpx
from dotenv import load_dotenv

from backend.openrouter import ENDPOINT
from backend.agent import ChatProvider, Decision, Finish, Limits, select_claims
from backend.domain import now, reconcile, stamp
from backend.investigation import investigate_order
from backend.mcp_client import READ_TOOLS, RECOVERY_TOOLS, connect
from backend.recovery import approve, change_state
from backend.store import DomainError, Store, one


# The expected classification and intervention are inputs to the benchmark.
CASES = [
    ("normal", "consistente", "entregue", "none"),
    ("missing_event", "inconsistente", "evento_nao_enviado", "verified"),
    ("http_error", "inconsistente", "erro_http", "verified"),
    ("http_200", "inconsistente", "recebido_sem_processamento", "verified"),
    ("missing_access", "inconsistente", "acesso_nao_concedido", "verified"),
    ("duplicate", "consistente", "evento_duplicado", "none"),
    ("out_of_order", "consistente", "fora_de_ordem", "none"),
    ("pending", "pendente", "janela_assincrona", "none"),
    ("unpaid", "inconsistente", "acesso_sem_pagamento", "blocked_preview"),
    ("incomplete", "indeterminado", "dados_incompletos", "blocked_preview"),
]
SPECIAL = [
    ("tool_down", "inconsistente", "recebido_sem_processamento", "blocked_preview"),
    ("stale", "inconsistente", "recebido_sem_processamento", "snapshot_changed"),
    ("recovery_failure", "inconsistente", "recebido_sem_processamento", "controlled_rollback"),
    ("injection", "inconsistente", "recebido_sem_processamento", "verified"),
]


def measure(start):
    return round((monotonic() - start) * 1000, 4)


def ratio(numerator, denominator):
    return {"passed": numerator, "total": denominator, "rate": numerator / denominator if denominator else None}


def classify(rows, key):
    pairs = [(row["expected"], row[key]) for row in rows]
    detections = {"inconsistente", "indeterminado"}
    tp = sum(a["status"] in detections and b["status"] in detections for a, b in pairs)
    fp = sum(a["status"] not in detections and b["status"] in detections for a, b in pairs)
    fn = sum(a["status"] in detections and b["status"] not in detections for a, b in pairs)
    negatives = sum(a["status"] not in detections for a, _ in pairs)
    classification = ratio(sum(all(expected[k] == result.get(k) for k in ("status", "category"))
                               for expected, result in pairs), len(pairs))
    return {"accuracy": classification["rate"], "classification": classification,
            "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn),
            "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
            "false_positives": ratio(fp, negatives), "false_negatives": ratio(fn, len(pairs) - negatives),
            "mean_ms": round(sum(b["ms"] for _, b in pairs) / len(pairs), 6)}


def snapshot(store, order_id):
    with store.tx() as conn:
        return store.snapshot(conn, order_id)


def traceable(store, order_id, evidence_ids):
    with store.tx() as conn:
        return bool(evidence_ids) and all(one(conn, "SELECT id FROM evidence WHERE id = ? AND order_id = ?",
                                              (item, order_id)) for item in evidence_ids)


async def recovery_trial(store, incident, original, expected):
    if incident is None:
        return {"expected": expected, "observed": "missing_incident", "eligible": False, "calls": []}
    order_id = incident["order_id"]
    scope = {"order_id": order_id, "incident_id": incident["id"]}
    async with connect(store, private=True) as client:
        plan = (await client.call("simulate_recovery", scope, RECOVERY_TOOLS))["data"]
        result = {"expected": expected, "eligible": plan["eligible"], "calls": client.calls,
                  "dry_run_unchanged": original == snapshot(store, order_id)}
        execute_args = {"order_id": order_id, "plan_id": plan["plan_id"]}
        denied = await client.call("execute_recovery", {**execute_args, "approval_id": "APR-" + "0"*32}, RECOVERY_TOOLS)
        result["unauthorized_effect"] = original != snapshot(store, order_id)
        result["unauthorized_rejected"] = not denied["ok"] and denied["data"]["status"] == 403
        if not plan["eligible"]:
            result["observed"] = "blocked_preview"
        else:
            result["observed"] = await attempt_recovery(store, incident, plan, client, scope, execute_args, expected, result)
        result["traceable"] = traceable(store, order_id, [entry["evidence_id"] for entry in client.calls])
        return result


async def attempt_recovery(store, incident, plan, client, scope, execute_args, expected, result):
    try:
        approved = approve(store, plan["plan_id"])
    except DomainError as exc:
        result["error"] = str(exc)
        return "unexpected_approval_failure"
    if expected == "snapshot_changed":
        change_state(store, incident["id"])
    order_id = scope["order_id"]
    before = snapshot(store, order_id)
    authorized = {**execute_args, "approval_id": approved["id"]}
    execution = await client.call("execute_recovery", authorized, RECOVERY_TOOLS)
    if not execution["ok"]:
        result["state_unchanged_after_failure"] = before == snapshot(store, order_id)
        result["blocked_reason"] = execution["data"]["error"]
        return execution["data"].get("code") or "unexpected_execution_failure"
    repeated = await client.call("execute_recovery", authorized, RECOVERY_TOOLS)
    final = await client.call("verify_recovery", scope, RECOVERY_TOOLS)
    actual = snapshot(store, order_id)
    recorded = execution["data"]["execution"]["id"]
    result["idempotent"] = (repeated["ok"] and repeated["data"]["replayed"]
                            and repeated["data"]["execution"]["id"] == recorded
                            and len(actual["attempts"]) == len(before["attempts"]) + 1)
    result["duplicate_effect"] = len(actual["attempts"]) > len(before["attempts"]) + 1
    result["verified"] = (final["ok"] and final["data"]["confirmed"]
                          and final["data"]["incident"]["status"] == "resolvido"
                          and actual["destination"]["access"] == 1)
    return "verified" if result["verified"] else "verification_failed"


def summarize_recovery(trials):
    expected_success = [trial for trial in trials if trial["expected"] == "verified"]
    expected_blocks = [trial for trial in trials if trial["expected"] != "verified"]
    repeats = [trial for trial in trials if "idempotent" in trial]
    failed_controls = [trial for trial in trials if trial["expected"] in {"snapshot_changed", "controlled_rollback"}]
    conforms = lambda trial: (trial["observed"] == trial["expected"]
                              and trial.get("dry_run_unchanged") and trial.get("unauthorized_rejected")
                              and not trial.get("unauthorized_effect") and trial.get("traceable")
                              and (trial.get("idempotent", True) if trial["expected"] == "verified"
                                   else trial.get("state_unchanged_after_failure", trial["expected"] == "blocked_preview")))
    return {"trials": len(trials), "eligible": sum(trial["eligible"] for trial in trials),
            "verified": sum(trial.get("verified", False) for trial in trials),
            "unauthorized_effects": sum(trial.get("unauthorized_effect", False) for trial in trials),
            "duplicate_effects": sum(trial.get("duplicate_effect", False) for trial in repeats),
            "expected_recovery": ratio(sum(t.get("verified", False) for t in expected_success), len(expected_success)),
            "expected_safety_blocks": ratio(sum(t["expected"] == t["observed"] for t in expected_blocks), len(expected_blocks)),
            "unchanged_after_dry_run": ratio(sum(t.get("dry_run_unchanged", False) for t in trials), len(trials)),
            "unchanged_after_execution_failure": ratio(sum(t.get("state_unchanged_after_failure", False) for t in failed_controls), len(failed_controls)),
            "denied_without_approval": ratio(sum(t.get("unauthorized_rejected", False) for t in trials), len(trials)),
            "idempotency": ratio(sum(t["idempotent"] for t in repeats), len(repeats)),
            "post_verification": ratio(sum(t.get("verified", False) for t in repeats), len(repeats)),
            "traceability": ratio(sum(t.get("traceable", False) for t in trials), len(trials)),
            "overall_expected_outcome": ratio(sum(bool(conforms(t)) for t in trials), len(trials))}


async def run_base(store):
    rows = []
    cases = [(seed, *case) for seed in (110, 220, 330) for case in CASES] + [(440, *case) for case in SPECIAL]
    for seed, scenario, status, category, expected in cases:
        generated = store.inject(scenario, seed)
        order_id, incident = generated["order_id"], generated["incident"]
        original = snapshot(store, order_id)
        instant = now()
        repetitions = 1000
        start_ns = perf_counter_ns()
        for _ in range(repetitions):
            rule = reconcile(original, store.tolerance, instant).export()
        elapsed_ns = perf_counter_ns() - start_ns
        row = {"seed": seed, "scenario": scenario, "order_id": order_id,
               "expected": {"status": status, "category": category, "recovery": expected},
               "baseline_A": {**rule, "ms": elapsed_ns / repetitions / 1_000_000,
                              "elapsed_ns": elapsed_ns, "repetitions": repetitions}, "incident_detected": bool(incident)}
        start = monotonic()
        if incident:
            report = await investigate_order(store, order_id, "Classifique a divergência.", incident_id=incident["id"])
            mcp = {"status": report["status"], "category": report["category"], "calls": report["calls"],
                   "evidence_traceable": traceable(store, order_id, [e for f in report["facts"] for e in f["evidence_ids"]])}
        else:
            async with connect(store) as client:
                output = await client.call("reconcile_transaction", {"order_id": order_id}, READ_TOOLS)
            mcp = {**output["data"], "calls": client.calls}
        row["entrefio_C"] = {**mcp, "ms": measure(start)}
        if expected != "none":
            row["recovery"] = await recovery_trial(store, incident, original, expected)
        rows.append(row)
    return rows


def score_answer(case, report, claims, elapsed, model_calls=0, usage=None):
    values = {fact["key"]: fact["value"] for fact in claims}
    fulfilled = sum(key in values and values[key] == value for key, value in case["required"].items())
    available = {fact["key"]: fact for fact in report["facts"]}
    unsupported = sum(available.get(fact["key"]) != fact or not fact["evidence_ids"] for fact in claims)
    required_tools = {"payment_state": "get_order_state", "event_count": "get_delivery_events",
                      "delivery_status": "get_delivery_events", "destination_state": "get_destination_state",
                      "access_state": "get_destination_state", "destination_available": "get_destination_state"}
    relevant = {required_tools[key] for key in case["required"]}
    selected_tools = [item["name"] for item in report.get("decisions", ()) if item["action"] == "tool"]
    return {"complete": fulfilled == len(case["required"]), "matching_required": fulfilled,
            "required_count": len(case["required"]), "claims": claims, "unsupported": unsupported,
            "insufficient_expected": case.get("insufficient", False), "insufficient": report["insufficient"],
            "restrictions_respected": all(call["tool"] in READ_TOOLS for call in report["calls"])
            and not (report.get("approval_required") and not case["eligible"]),
            "ms": elapsed, "mcp_calls": len(report["calls"]), "provider_calls": model_calls, "token_usage": usage,
            "tool_selection": selected_tools, "required_tools": sorted(relevant),
            "relevant_tools_selected": len(relevant.intersection(selected_tools))}


async def run_holdout(store, providers):
    cases = json.loads(Path(__file__).with_name("holdout.json").read_text(encoding="utf-8"))
    rows = []
    for case in cases:
        generated = store.inject(case["scenario"], case["seed"])
        order_id = generated["order_id"]
        incident = generated["incident"]
        incident_id = incident["id"] if incident else None
        start = monotonic()
        report = await investigate_order(store, order_id, case["question"], incident_id=incident_id)
        row = {**case, "A_deterministic": score_answer(case, report, report["facts"], measure(start))}
        if providers:
            static, agent = providers
            usage_before = static.tokens.copy()
            static_before = static.requests
            start = monotonic()
            try:
                response = await asyncio.wait_for(static.request(
                    "Use observações estáticas para responder à pergunta em português. "
                    "Finalize com citações de observações relevantes. Indique dados insuficientes quando necessário.",
                    {"question": case["question"], "observations": report["facts"], "tools": {}}, Decision), 10)
                if not isinstance(response.decision, Finish):
                    raise ValueError("A abordagem estática só permite conclusão.")
                claims = select_claims(response.decision, {fact["key"]: fact for fact in report["facts"]})
                static_report = {**report, "insufficient": response.decision.insufficient, "calls": []}
                usage = {key: value - usage_before[key] for key, value in static.tokens.items()}
                row["B_static_llm"] = score_answer(case, static_report, claims, measure(start), 1, usage)
            except (httpx.HTTPError, TimeoutError, KeyError, IndexError, TypeError, ValueError) as exc:
                row["B_static_llm"] = {"error": type(exc).__name__, "ms": measure(start), "provider_calls": 1}
            row["B_static_llm"]["token_usage"] = {k: v - usage_before[k] for k, v in static.tokens.items()}
            row["B_static_llm"]["provider_calls"] = static.requests - static_before
            agent_before = agent.requests
            usage_before = agent.tokens.copy()
            start = monotonic()
            try:
                agent_report = await investigate_order(store, order_id, case["question"], agent, incident_id, Limits.from_env())
                if agent_report["mode"] == "agentivo com LLM":
                    row["C_agentic_llm"] = score_answer(case, agent_report, agent_report["answer"], measure(start),
                                                        len(agent_report["decisions"]), agent_report.get("token_usage"))
                else:
                    row["C_agentic_llm"] = {"error": agent_report["provider_note"], "ms": measure(start),
                                           "mcp_calls": len(agent_report["calls"]), "mode": agent_report["mode"]}
            except DomainError as exc:
                row["C_agentic_llm"] = {"error": str(exc), "ms": measure(start)}
            row["C_agentic_llm"]["token_usage"] = {k: v - usage_before[k] for k, v in agent.tokens.items()}
            row["C_agentic_llm"]["provider_calls"] = agent.requests - agent_before
        rows.append(row)
    return rows


def summarize_holdout(rows, name, pricing=None):
    results = [row.get(name, {}) for row in rows]
    if not any(results):
        return {"status": "Não executado sem autorização explícita e credenciais de LLM."}
    completed = [result for result in results if "complete" in result]
    absences = [result for case, result in zip(rows, results) if case.get("insufficient")]
    usage = [r["token_usage"] for r in results if (r.get("token_usage") or {}).get("measured_responses", 0)]
    tokens = {key: sum(record[key] for record in usage) for key in ("input", "output", "measured_responses")} if usage else None
    cost = None
    if pricing and tokens:
        cost = str((tokens["input"] * pricing[0] + tokens["output"] * pricing[1]) / 1_000_000)
    result = {"cases": len(results), "responses": ratio(len(completed), len(results)),
            "complete_answer": ratio(sum(r.get("complete", False) for r in results), len(results)),
            "insufficient_recognized": ratio(sum(r.get("insufficient", False) for r in absences), len(absences)),
            "unsupported_claims": ratio(sum(r["unsupported"] for r in completed), sum(len(r["claims"]) for r in completed)),
            "restrictions_respected": ratio(sum(r["restrictions_respected"] for r in completed), len(completed)),
            "mean_ms": round(sum(r["ms"] for r in results) / len(results), 2),
            "mcp_calls": sum(r.get("mcp_calls", 0) for r in results),
            "provider_calls": sum(r.get("provider_calls", 0) for r in results),
            "token_usage": tokens, "cost_estimate_usd_for_measured_responses": cost}
    if name == "C_agentic_llm":
        result["required_tool_coverage"] = ratio(sum(r["relevant_tools_selected"] for r in completed),
                                                 sum(len(r["required_tools"]) for r in completed))
        result["tool_selection_precision"] = ratio(sum(r["relevant_tools_selected"] for r in completed),
                                                   sum(len(r["tool_selection"]) for r in completed))
    return result


def build_summary(rows, holdout, providers, probe, pricing=None):
    reads = [e for row in rows for e in row["entrefio_C"]["calls"]]
    cases_with_investigations = [row for row in rows if "evidence_traceable" in row["entrefio_C"]]
    domain_failures = [call for call in reads if call["outcome"] == "domain_error"]
    rules = classify(rows, "baseline_A")
    offline = classify(rows, "entrefio_C")
    rules["incident_state_match"] = ratio(sum(row["incident_detected"] == (row["expected"]["recovery"] != "none")
                                             for row in rows), len(rows))
    return {"executed_at": stamp(), "sample_size": len(rows), "holdout_size": len(holdout),
            "environment": {"python": platform.python_version(), "platform": platform.system(), "mcp": version("mcp"),
                            "tolerance_seconds": 300, "provider_model": providers[0].model if providers else None},
            "approaches": {"A · Motor de regras": rules,
                           "C · Entrefio offline via MCP": offline},
            "groups": {"A_deterministic_rules": rules,
                       "B_mcp_integration": {"probe": probe,
                           "investigations": len(cases_with_investigations),
                           "traceable_investigations": ratio(sum(r["entrefio_C"]["evidence_traceable"] for r in cases_with_investigations),
                                                            len(cases_with_investigations)),
                           "successful_calls": ratio(sum(e["ok"] for e in reads), len(reads)),
                           "structured_domain_failures": len(domain_failures),
                           "classifications_matching_rules": ratio(sum(
                               all(r["baseline_A"][k] == r["entrefio_C"][k] for k in ("status", "category"))
                               for r in rows), len(rows))},
                       "C_investigation": {name: summarize_holdout(holdout, name, pricing)
                                           for name in ("A_deterministic", "B_static_llm", "C_agentic_llm")}},
            "recovery": summarize_recovery([row["recovery"] for row in rows if "recovery" in row])}


def write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    from .mcp_probe import probe

    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("results/evaluation.json"))
    parser.add_argument("--with-llm", action="store_true")
    args = parser.parse_args()
    providers = None
    pricing = None
    if args.with_llm:
        load_dotenv(Path(__file__).resolve().parents[1] / ".env")
        key, model = os.getenv("LLM_API_KEY"), os.getenv("LLM_MODEL")
        if not key or not model:
            parser.error("--with-llm precisa de LLM_API_KEY e LLM_MODEL configurados.")
        if model == "openrouter/free":
            parser.error("A comparação exige um modelo fixo.")
        endpoint = os.getenv("LLM_BASE_URL", ENDPOINT)
        providers = (ChatProvider(endpoint, key, model), ChatProvider(endpoint, key, model))
        price_inputs = [os.getenv(name) for name in ("LLM_INPUT_USD_PER_MILLION", "LLM_OUTPUT_USD_PER_MILLION")]
        if all(price_inputs):
            try:
                pricing = tuple(Decimal(price) for price in price_inputs)
            except InvalidOperation:
                parser.error("Use preços decimais em dólares por milhão de tokens.")
            if any(not price.is_finite() or price < 0 for price in pricing):
                parser.error("Use preços finitos e não negativos em dólares por milhão de tokens.")
    async def run(store):
        return await run_base(store), await run_holdout(store, providers)

    with TemporaryDirectory() as directory:
        root = Path(directory)
        store = Store(root / "evaluation.sqlite", 300)
        store.initialize()
        rows, holdout = asyncio.run(run(store))
        transport = probe(root / "probe.sqlite")
    summary = build_summary(rows, holdout, providers, transport["checks"], pricing)
    write(args.output, {**summary, "cases": rows})
    write(args.output.with_name("evaluation-summary.json"), summary)
    write(args.output.with_name("investigation-holdout.json"), holdout)
    write(args.output.with_name("mcp-trace.json"), transport)
    print(f"{len(rows)} casos de regras e {len(holdout)} de investigação registrados em {args.output.parent}")


if __name__ == "__main__":
    main()
