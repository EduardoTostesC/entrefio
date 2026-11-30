# Integração MCP

O SDK oficial 1.30.0 fornece o servidor FastMCP e o cliente `ClientSession`. O host Entrefio chama `initialize`, `list_tools` e `call_tool` sobre stdio. A resposta estruturada inclui referência de evidência, pedido, correlação e erro de domínio quando aplicável. [Protocolo MCP](https://modelcontextprotocol.io/) · [SDK Python v1](https://py.sdk.modelcontextprotocol.io/v1/)

| Ferramenta | Entradas | Escopo |
|---|---|---|
| `get_order_state` | Pedido | Pedido e pagamento |
| `get_delivery_events` | Pedido | Eventos e tentativas com status HTTP |
| `get_destination_state` | Pedido | Processamento e acesso |
| `reconcile_transaction` | Pedido | Classificação e elegibilidade |
| `estimate_impact` | Pedido e incidente | Valor bruto, duração e operações |
| `simulate_recovery` | Pedido e incidente | Dry run e registro de plano |
| `execute_recovery` | Pedido, plano e aprovação | Escrita no sandbox privado |
| `verify_recovery` | Pedido e incidente | Leitura de estado e encerramento no backend privado |

Exemplo de configuração de um host MCP que aceite a seção `mcpServers`. Substitua os caminhos pelos absolutos da sua instalação. Use a mesma tolerância do backend ao compartilhar a base.

```json
{
  "mcpServers": {
    "entrefio": {
      "command": "C:/projetos/entrefio/.venv/Scripts/python.exe",
      "args": ["-m", "backend.mcp_server", "--db", "C:/projetos/entrefio/data/entrefio.sqlite", "--tolerance", "300"],
      "cwd": "C:/projetos/entrefio"
    }
  }
}
```

Caso o host ignore `cwd`, execute um wrapper que entre na raiz antes de iniciar o Python. A sessão padrão permite consultas e o dry run. A execução com aprovação é iniciada pelo backend privado. Para validar o protocolo localmente, execute `python -m pytest tests/test_mcp.py -q` no ambiente virtual.

## Verificação independente

Execute `python -m evaluation.mcp_probe` a partir da raiz. Esse cliente envia JSON-RPC por stdio sem usar o cliente Python MCP do Entrefio. O [rastro bruto](../results/mcp-trace.json) registra inicialização, descoberta, os contratos, chamadas válidas e inválidas, uma falha de domínio, persistência da evidência e o código de saída após fechar stdin.

O MCP Inspector oficial é uma alternativa para verificação manual. Com uma versão de Node compatível com o Inspector, abra o executável pelo console na raiz, configure transporte **STDIO**, use o Python absoluto do ambiente virtual como comando e informe os argumentos `-m backend.mcp_server --db data/inspector.sqlite`. Conecte, liste as ferramentas e consulte `reconcile_transaction` com `order_id=PED-0001`. O Inspector não integrou a execução registrada. [Documentação do MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector)

Para examinar os parâmetros exatos, campos obrigatórios, padrões de IDs e tipos retornados das oito ferramentas, execute `python -m backend.cli tools` ou abra o [inventário exportado](../submission/evidence/tools.json). Todas devolvem o envelope com tool, order_id, correlation_id, evidence_id, created_at, ok e data. Um pedido inexistente pode não ter evidência persistida. Um argumento inválido é rejeitado por esquema; uma leitura indisponível retorna erro de domínio estruturado. As cinco primeiras ferramentas da tabela são as permitidas na investigação. Simular, executar e verificar são operações distintas do fluxo supervisionado. O cliente independente efetivamente ensaiado foi a sonda JSON-RPC; nenhum IDE externo foi homologado nesta fase.
