"""Verificação local e ensaio opcional de INC-0001 com orçamento compartilhado."""
import argparse
import asyncio
import json
import os
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Literal

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel

from backend.agent import ChatProvider, Limits
from backend.domain import stamp
from backend.investigation import investigate
from backend.openrouter import ENDPOINT, MODELS, PRIMARY, RequestBudget
from backend.store import Store


class Ping(BaseModel):
    status: Literal["ok"]


async def check(live, record):
    key = os.getenv("LLM_API_KEY")
    model = os.getenv("LLM_MODEL", PRIMARY)
    endpoint = os.getenv("LLM_BASE_URL", ENDPOINT).rstrip("/")
    record.update(requested_model=model, endpoint_valid=endpoint == ENDPOINT,
                  key_present=bool(key), request_count=0, status="apenas configuração")
    if endpoint != ENDPOINT or model not in MODELS:
        raise ValueError("Configuração fora da lista gratuita.")
    if not key:
        record["status"] = "credencial local ausente"
        return
    if not live:
        return
    budget = RequestBudget()
    budget.reserve()
    record["request_count"] = 1
    async with httpx.AsyncClient(timeout=15, trust_env=False) as client:
        catalog = await client.get(ENDPOINT + "/models")
        record["catalog_http"] = catalog.status_code
        if catalog.status_code == 429:
            budget.defer(catalog.headers.get("Retry-After"))
        catalog.raise_for_status()
        item = next((m for m in catalog.json()["data"] if m["id"] == model), None)
        if item is None:
            raise ValueError("Modelo ausente no catálogo.")
        pricing = item["pricing"]
        if any(Decimal(pricing[field]) != 0 for field in ("prompt", "completion")) or any(
                Decimal(price) != 0 for price in pricing.values() if price is not None):
            raise ValueError("Preço zero não confirmado.")
        record["pricing"] = pricing
    provider = ChatProvider(ENDPOINT, key, model, budget=budget)
    start = perf_counter()
    try:
        await provider.request("Retorne o objeto JSON solicitado.", {"status": "ok"}, Ping)
        record["ping"] = {"validated": True, "http": provider.last_status, "model": provider.actual_model,
                          "tokens": provider.tokens.copy(), "ms": round((perf_counter()-start)*1000)}
        if model == "openrouter/free":
            record["status"] = "diagnóstico do roteador concluído"
            return
        with TemporaryDirectory() as directory:
            store = Store(Path(directory) / "sandbox.sqlite", 300)
            store.initialize()
            start = perf_counter()
            report = await investigate(store, "INC-0001", "Compare o recebimento do webhook e o acesso do comprador.",
                                       provider, Limits.from_env())
            record["investigation"] = {k: report.get(k) for k in
                ("mode", "model", "decisions", "calls", "answer", "insufficient", "provider_note", "token_usage")}
            record["investigation"]["ms"] = round((perf_counter()-start)*1000)
            selected = [d["name"] for d in report["decisions"] if d["action"] == "tool"]
            cited = {fact["key"]: fact["value"] for fact in report["answer"]}
            complete = (report["mode"] == "agentivo com LLM" and selected
                        and cited.get("delivery_status") == "accepted" and cited.get("access_state") == "absent"
                        and not report["insufficient"])
            record["status"] = "investigação validada" if complete else "investigação sem validação completa"
    finally:
        record.update(request_count=1 + provider.requests, last_http=provider.last_status,
                      reported_model=provider.actual_model, tokens=provider.tokens, attempts=provider.history)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Autoriza o teste gratuito no orçamento local.")
    parser.add_argument("--output", type=Path, default=Path("results/provider-validation.json"))
    args = parser.parse_args()
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    record = {"at": stamp()}
    try:
        asyncio.run(check(args.live, record))
    except (httpx.HTTPError, ValueError, KeyError, TimeoutError) as exc:
        record.update(status="falha", error_type=type(exc).__name__)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print(record["status"], "·", args.output)
    if args.live and record["status"] not in {"investigação validada", "diagnóstico do roteador concluído"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
