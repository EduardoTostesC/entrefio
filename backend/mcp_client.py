import sys
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from time import monotonic

from jsonschema import Draft202012Validator
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.shared.exceptions import McpError

from .store import DomainError, Store


READ_TOOLS = frozenset({"get_order_state", "get_delivery_events", "get_destination_state",
                        "reconcile_transaction", "estimate_impact"})
RECOVERY_TOOLS = frozenset({"simulate_recovery", "execute_recovery", "verify_recovery"})


class ToolClient:
    def __init__(self, session, tools, initialized, max_calls=8):
        self.session = session
        self.tools = {tool.name: tool for tool in tools}
        self.initialized = initialized
        self.max_calls = max_calls
        self.calls = []

    def validate(self, name, arguments, permitted, scope=None):
        if name not in permitted or name not in self.tools:
            raise DomainError("Ferramenta indisponível nesta etapa.", 422)
        if len(self.calls) >= self.max_calls:
            raise DomainError("Limite de chamadas MCP atingido.", 429)
        schema = self.tools[name].inputSchema
        if set(arguments) - schema.get("properties", {}).keys() or not Draft202012Validator(schema).is_valid(arguments):
            raise DomainError("Argumentos incompatíveis com o contrato MCP.", 422)
        if scope is not None and any(scope.get(key) != value for key, value in arguments.items()):
            raise DomainError("Argumentos fora do escopo da investigação.", 422)

    async def call(self, name, arguments, permitted, scope=None):
        self.validate(name, arguments, permitted, scope)
        start = monotonic()
        record = {"tool": name, "ok": False, "evidence_id": None, "outcome": "protocol_error"}
        if permitted == READ_TOOLS or name in READ_TOOLS:
            record["arguments"] = {key: value for key, value in arguments.items() if key in {"order_id", "incident_id"}}
        self.calls.append(record)
        try:
            result = await self.session.call_tool(name, arguments)
        except (McpError, OSError, TimeoutError) as exc:
            raise DomainError(f"Falha de protocolo na ferramenta {name}.", 503) from exc
        finally:
            record["duration_ms"] = round((monotonic() - start) * 1000, 2)
        output = result.structuredContent
        if (result.isError or not output or output.get("tool") != name
                or output.get("order_id") != arguments.get("order_id")):
            raise DomainError(f"Resposta MCP inválida na ferramenta {name}.", 503)
        record.update({key: output[key] for key in ("ok", "evidence_id", "created_at")})
        record["outcome"] = "success" if record["ok"] else "domain_error"
        return output


@asynccontextmanager
async def connect(store: Store, private=False, generation=None, max_calls=8):
    if generation is None:
        with store.tx() as conn:
            generation = store.generation(conn)
    arguments = ["-m", "backend.mcp_server", "--db", str(store.path), "--tolerance", str(store.tolerance)]
    arguments.extend(("--generation", generation))
    if private:
        arguments.append("--private")
    parameters = StdioServerParameters(command=sys.executable, args=arguments,
                                       cwd=Path(__file__).resolve().parents[1])
    try:
        async with stdio_client(parameters) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=7)) as session:
                initialized = await session.initialize()
                discovered = await session.list_tools()
                yield ToolClient(session, discovered.tools, initialized, max_calls)
    except BaseExceptionGroup as exc:
        # AnyIO may wrap a single domain failure at each context boundary.
        cause = exc
        while isinstance(cause, BaseExceptionGroup) and len(cause.exceptions) == 1:
            cause = cause.exceptions[0]
        if isinstance(cause, DomainError):
            raise cause from exc
        if isinstance(cause, (McpError, OSError, TimeoutError)):
            raise DomainError("Sessão MCP indisponível ou tempo de resposta excedido.", 503) from exc
        raise
    except (McpError, OSError, TimeoutError) as exc:
        raise DomainError("Sessão MCP indisponível ou tempo de resposta excedido.", 503) from exc
