"""Cliente de terminal para o sandbox Entrefio."""
import argparse
import asyncio
import json
import os
from pathlib import Path

from dotenv import load_dotenv

from .agent import ChatProvider, Limits
from .investigation import investigate_order
from .mcp_client import connect
from .openrouter import ENDPOINT, PRIMARY
from .store import DomainError, Store, one


async def run(args):
    tolerance = int(os.getenv("ENTREFIO_TOLERANCE_SECONDS", "300"))
    if not 1 <= tolerance <= 86400:
        raise ValueError("Tolerância fora do intervalo permitido.")
    store = Store(args.db, tolerance)
    store.initialize()
    if args.command == "tools":
        async with connect(store) as client:
            return {"tools": [tool.model_dump(mode="json", exclude_none=True) for tool in client.tools.values()]}

    provider = None
    if args.local_model:
        provider = ChatProvider("http://127.0.0.1:11434/v1", "", args.local_model)
    elif args.live:
        key = os.getenv("LLM_API_KEY")
        if not key or os.getenv("ENTREFIO_OFFLINE") == "1":
            raise ValueError("Para investigação remota, configure a credencial e desative o modo offline.")
        provider = ChatProvider(os.getenv("LLM_BASE_URL", ENDPOINT), key, os.getenv("LLM_MODEL", PRIMARY))
    with store.tx() as conn:
        incident = one(conn, "SELECT id FROM incidents WHERE order_id=?", (args.order,))
    limits = Limits.from_env()
    if args.local_model:
        limits = Limits(limits.iterations, limits.calls, seconds=90, turn_seconds=45)
    report = await investigate_order(store, args.order, args.question, provider,
                                     incident["id"] if incident else None, limits)
    return {"order_id": args.order, "provider_calls": provider.requests if provider else 0, **report}


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    parser = argparse.ArgumentParser(description="Descubra ferramentas e investigue pedidos via MCP por stdio.")
    parser.add_argument("--db", type=Path, default=Path(os.getenv("ENTREFIO_DB", "data/entrefio.sqlite")))
    parser.add_argument("--output", type=Path, help="Salva o mesmo JSON apresentado no terminal.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("tools", help="Lista os contratos descobertos na sessão MCP.")
    investigation = commands.add_parser("investigate", help="Investiga um pedido do sandbox.")
    investigation.add_argument("order")
    investigation.add_argument("question")
    modes = investigation.add_mutually_exclusive_group()
    modes.add_argument("--live", action="store_true", help="Utiliza o provedor gratuito configurado.")
    modes.add_argument("--local-model", choices=("gemma3:4b", "qwen3:8b"), help="Usa um modelo já instalado no Ollama local.")
    investigation.add_argument("--summary", action="store_true", help="Resume no terminal e preserva a exportação JSON.")
    args = parser.parse_args()
    if args.command == "investigate" and not 3 <= len(args.question.strip()) <= 500:
        parser.error("Informe uma pergunta de 3 a 500 caracteres.")
    if args.output and (args.output.suffix.lower() != ".json" or args.output.resolve() == args.db.resolve()):
        parser.error("Use um caminho .json diferente do banco.")
    try:
        result = asyncio.run(run(args))
    except (DomainError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    data = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data + "\n", encoding="utf-8")
    if args.command == "investigate" and args.summary:
        print(result["question"], result["mode"], result.get("model", ""), result["summary"], sep="\n")
        for call in result["calls"]:
            print(call["step"], call["tool"], call["outcome"], call["evidence_id"])
        if result["provider_note"]:
            print(result["provider_note"])
    else:
        print(data)


if __name__ == "__main__":
    main()
