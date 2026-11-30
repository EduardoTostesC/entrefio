# Entrefio v1.0.0-rc2 • relatório de validação

Em 27/11/2026 foi preparada uma candidata local com o console redesenhado e o adaptador configurado para modelos gratuitos do OpenRouter. A RC1 permaneceu em release. Antes das alterações, o checkout sem commits teve o estado Git registrado em .tools/phase4-20261127020820, junto a um snapshot local. Os 38 testes originais passaram na linha de base.

## O que mudou

- Identidade vetorial própria, favicon, títulos por tela, Geist e Geist Mono locais. Navegação para as filas de investigação e recuperação e identificação da configuração do sandbox. Componentes em frontend/src/main.tsx, journey.tsx, workspace.tsx, types.ts e style.css. [Design system](design-system.md)
- A jornada mostra as cinco dimensões observadas no pedido. As chamadas de leitura apresentam escopo validado, duração e referência. O plano explicita o efeito no destino, a autorização e a necessidade de reconsulta. O fluxo continua usando a API existente. [Revisão e capturas](ux-review.md)
- O adaptador registra tentativas HTTP, duração, status, modelo devolvido e tokens disponíveis. O orçamento transacional abrange configuração ao vivo, API e avaliação do checkout. Os critérios do conjunto reservado foram preservados. [Adaptador](../backend/agent.py) · [Contador](../backend/openrouter.py) · [Procedimento](../evaluation/provider_check.py)

## Testes e resultados

| Verificação | Resultado |
|---|---|
| Pytest | 41 aprovados, incluindo os 38 anteriores e três controles de roteamento, orçamento e 429. Um aviso de depreciação da Starlette no cliente de testes. |
| Dependências e build | pip check aprovado, pip-audit sem vulnerabilidade conhecida nos requisitos fixados, npm ci com zero vulnerabilidades reportadas, TypeScript e Vite concluídos. |
| MCP real por stdio | Oito contratos. 121 de 122 leituras com sucesso e uma indisponibilidade esperada do destino. Os dois caminhos classificaram 34 de 34 casos conforme os rótulos. |
| Recuperação | 22 de 22 dry runs preservaram o estado. As 13 correções previstas foram verificadas. Nove controles bloquearam a ação como esperado. Zero efeitos indevidos em 22 tentativas e zero duplicações em 13 repetições. |
| Perguntas reservadas | Oito de oito completas no modo determinístico. Os ramos com modelo remoto permaneceram sem execução. |
| Navegador | Chrome exercitou identificação, investigação, simulação, aprovação, execução, verificação, auditoria e restauração. Também verificou bloqueio sem pagamento, informação insuficiente, foco por teclado, recarga e fallback explícito. |
| Evidência visual | 12 capturas anteriores e 42 novas, com verificações de largura em três viewports. |
| Provedor real | Catálogo público consultado e preços zero observados. A chave local estava ausente. Sem autenticação, inferência, consumo medido de tokens ou prova de seleção dinâmica pelo modelo real. |

[Resumo experimental](../results/evaluation-summary.json) · [Registro MCP](../results/mcp-trace.json) · [Critérios e cota do provedor](provider-validation.md)

## Reprodução e pendências

No Windows, instale com scripts/setup.ps1 e inicie com scripts/start.ps1. Para repetir testes, build, avaliação e navegação use o verificador abaixo a partir do checkout. O navegador de teste usa Chrome e playwright-core instalado localmente em .tools/node_modules ou resolvível pelo Node. O ambiente usado tem Playwright Core 1.58.2.

```powershell
.\.venv\Scripts\python.exe scripts/verify.py --browser
.\.venv\Scripts\python.exe scripts/verify.py --archive release/entrefio-v1.0.0-rc2.zip --browser
```

A distribuição local inclui ZIP, manifesto, checksum e registro da instalação isolada na pasta release. Para ativar o ensaio autenticado, configure uma chave substituta em LLM_API_KEY e execute o procedimento documentado. As comparações experimentais permanecem pendentes da cota disponível. O enunciado oficial também precisa ser conferido antes da submissão. Não houve deploy ou publicação.
