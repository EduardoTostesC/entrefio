# Progresso e validação

## RC4 • 27/11/2026

A linha de base preservou os 42 testes. O OpenRouter aceitou o ping e devolveu o modelo configurado. O primeiro ensaio de investigação terminou em fallback. A CLI repetiu o caso A com orçamento de saída ajustado e obteve uma conclusão agentiva em quatro respostas, sem fallback. Quatro de quatro fatos citados foram reconstruídos do SQLite e conferidos. A leitura adicional de pagamento ficou fora das duas dimensões estritamente solicitadas. O ensaio local com Ollama terminou em fallback. O checkout consumiu nove de dez requisições remotas acumuladas. TypeScript, Vite, pip check e Chrome passaram. A suíte ampliada e a instalação isolada constam do relatório externo de verificação da RC4. [Ensaio real](provider-validation.md) · [Conferência das citações](../results/rc4-evidence-check.json)

## RC3 • 27/11/2026

O preflight encontrou a chave de LLM ausente. O saldo local permaneceu em nove requisições. O backend executou os três casos sintéticos via CLI e MCP por stdio em diretório sem frontend. Foram aprovados os 41 testes anteriores e um novo teste de independência, totalizando 42. O build TypeScript/Vite passou. O conjunto reservado continua congelado. [Relatório da RC3](rc3-report.md) · [Dossiê de submissão](../submission/README.md)

## Fase 4 • 27/11/2026

RC1 preservada. Os 38 testes originais passaram antes do redesign e a suíte posterior aprovou 41. Build e navegação em Chrome concluíram, com 42 capturas em três resoluções. Os mesmos 34 casos, 22 ensaios de recuperação e oito perguntas offline reproduziram os desfechos esperados. O catálogo público do OpenRouter confirmou preços zero. A falta de chave configurada no arquivo local impediu o ping autenticado e o ensaio real do modelo. [Relatório e comandos](rc2-report.md) · [Estado do provedor](provider-validation.md)

## Fase 3 • 26/11/2026

O escopo funcional foi congelado em snapshot local antes da preparação da RC. O conjunto reservado permaneceu idêntico. Os 38 testes passaram, com um aviso de depreciação no cliente de testes. Build, pip check, auditorias de dependências e navegação em Chrome concluíram. O ensaio em navegador também confirmou o fallback explícito quando um endpoint local está indisponível.

O motor acertou 34/34 casos. A medição em lotes de mil classificações por caso registrou média de 0,003556 ms. As 121/122 leituras MCP incluem uma falha esperada. Houve 13/13 recuperações, 9/9 bloqueios e 8/8 perguntas completas no roteiro offline. Nenhuma chamada a modelo real foi autorizada ou executada. O relatório documenta limites, reprodução e evidências. O registro da verificação do ZIP acompanha a distribuição local em release. [Relatório da RC](final-report.md)

## Fase 2 · Auditoria e validação competitiva

Esta fase revisou o código e reproduziu a base de 23 testes antes dos incrementos. Os achados, severidades e correções foram registrados na [auditoria técnica](technical-audit.md). O [registro de evidências](submission-evidence.md) reúne comparação com a fase inicial, comandos, capturas e pendências.

| Verificação | Resultado |
|---|---|
| `python scripts/verify.py` | Build, 38 testes aprovados, zero falhas e avaliação de 34 casos e oito perguntas reservadas. Um aviso de depreciação do cliente de teste Starlette. |
| `python scripts/verify.py --isolated` | Instalação a partir do ZIP em novo ambiente, sete pedidos semeados, build, 38 testes aprovados e avaliação regenerada na pasta temporária. |
| `python -m evaluation.mcp_probe` | Oito contratos validados, resposta estruturada, falhas controladas e processo encerrado com código zero. |
| `node scripts/browser-check.cjs` | Casos A, B e C, carregamento com erro, busca vazia, navegação por teclado, auditoria e restauração. Dez capturas geradas. |
| `pip-audit -r requirements.txt --no-deps --disable-pip` e auditoria do `npm ci` | Zero vulnerabilidades conhecidas reportadas. |

O repositório ainda está sem histórico em `main` e sem identidade de autoria Git configurada. As alterações da fase estão no diretório de trabalho.

O próximo incremento depende do enunciado oficial. A avaliação externa do LLM depende de configuração e autorização de uso de um provedor. Os resultados offline estão no [resumo experimental](../results/evaluation-summary.json).

## Fase 1 · Fundação

**Execução em 26/11/2026.** Windows, Python 3.12.10, Node.js 22.22.0, MCP Python SDK 1.30.0 e Vite 7.3.8.

| Etapa | Entrega verificada | Arquivos principais |
|---|---|---|
| P0 · Fundação | Modelagem SQLite, indicadores, dados com sementes e regras de reconciliação | `AGENTS.md`, `PLANS.md`, `backend/schema.sql`, `backend/store.py`, `backend/domain.py`, `backend/sandbox.py`, `tests/test_domain.py` |
| P1 · Núcleo MCP | Descoberta e chamadas stdio pelo SDK oficial, contratos tipados, investigação persistida e provedor opcional | `backend/contracts.py`, `backend/mcp_server.py`, `backend/mcp_client.py`, `backend/investigation.py`, `tests/test_mcp.py` |
| P2 · Recuperação | Dry run, prova de aprovação, impressão do estado, transação idempotente, reconsulta e auditoria | `backend/recovery.py`, `backend/api.py`, `tests/test_recovery.py` |
| P3 · Interface | Dashboard, filtros, investigação, linha do tempo, recuperação e auditoria com a API local | `frontend/` |
| P4 · Validação | Laboratório de falhas, ensaio comparativo, métricas e saídas brutas | `evaluation/run.py`, `results/evaluation.json` |
| P5 · Demonstração | Instalação reproduzível, roteiro, referências, escopo e limitações | `README.md`, `.env.example`, `requirements.txt`, `scripts/`, `docs/` |

## Comandos e verificações

- `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1` instalou a partir das versões fixadas e compilou o console com `npm ci` e `npm run build`.
- `powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1` iniciou Uvicorn em loopback. A raiz HTTP retornou 200 e a API retornou sete pedidos e quatro incidentes ativos após a inicialização.
- `python -m pytest -q` no ambiente virtual executou 23 testes. Passaram 23 e falharam zero. Houve um aviso de depreciação no cliente de teste da Starlette.
- O ensaio em Chrome com Playwright usou a aplicação e uma base isolada. Verificou investigação, dry run, aprovação, execução, reconsulta, bloqueio no segundo incidente, auditoria, restauração e largura móvel de 390 px.
- `python -m pip check`, `pip-audit -r requirements.txt --no-deps --disable-pip` e `npm audit` concluíram sem dependências incompatíveis ou vulnerabilidades conhecidas reportadas nas versões finais.
- `python -m evaluation.run` executou 34 casos em um banco temporário e gravou os resultados brutos.

## Resultados observados

O motor de regras e o Entrefio via MCP classificaram corretamente 34 de 34 casos. O Entrefio fez 122 chamadas de investigação ou reconciliação. As 22 investigações apresentaram referências de evidência rastreáveis e a classificação coincidiu com o retorno do MCP. Esse resultado mede o mesmo motor de regras pelos dois caminhos.

Os 22 dry runs preservaram o estado operacional. Entre 15 planos elegíveis, 13 recuperações foram verificadas e rastreadas. Os dois controles elegíveis restantes bloquearam a execução após mudança de estado ou falha transacional e preservaram o estado observado antes da tentativa. Foram registrados zero efeitos não autorizados e zero efeitos duplicados nos ensaios. [Resultados brutos da Fase 1](../results/evaluation-phase1.json)

## Pendências

O baseline com LLM estático e o uso de um provedor real pelo agente exigem credenciais. A classificação e a recuperação acima foram medidas no modo determinístico. O próximo incremento prioritário é cotejar o protótipo e a evidência de execução com o enunciado oficial. Para repetir o fluxo, siga o [README](../README.md) e o [roteiro de demonstração](demo-script.md).
