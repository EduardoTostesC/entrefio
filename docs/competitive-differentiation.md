# Diferenciação técnica

| Capacidade | Evidência no protótipo |
|---|---|
| Reconciliação entre sistemas | O cenário principal cruza pagamento, HTTP 200 e ausência de acesso em três pontos independentes. [Captura da investigação](screenshots/desktop-investigacao.png) |
| Diagnóstico auditável | A resposta usa IDs que abrem os payloads persistidos. O cliente independente exercita contratos de entrada e saída fora do host Entrefio. [Rastro JSON-RPC](../results/mcp-trace.json) |
| Investigação que adapta a próxima leitura | O adaptador permite escolher a ferramenta pelo retorno anterior. O teste HTTP simulado verifica decisões, tempo limite, escopo e parada. [Validação do agente](agent-validation.md) |
| Recuperação controlada | Um estado divergente passa por prévia, aprovação, validação, execução transacional e nova leitura. A avaliação verifica resultados esperados e controles. [Resumo experimental](../results/evaluation-summary.json) |
| Avaliação de comportamento seguro | O roteiro inclui cobrança sem aprovação e insuficiência de registros. Os resultados incluem caminhos bloqueados, preservação e idempotência. [Roteiro](demo-script.md) |

O alcance da evidência é um sandbox de comércio digital com dados sintéticos. As medições com regras e MCP compartilham a lógica de classificação. Ainda não há comparação com produto comercial, infraestrutura interna da YouShop ou qualidade de um LLM real.
