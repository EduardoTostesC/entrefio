# Evidências de entrega técnica

Para a entrega atual, consulte a [matriz de evidências da RC4](../submission/claims-and-evidence.md). O restante deste documento registra a etapa anterior.

**Entrefio · Fase 2.** Proposta independente para o Programa de Estágio YouShop 2027, com prioridade em Desenvolvimento · Integrações com Agentes de IA.

| Afirmação | Evidência |
|---|---|
| Uma operação pode ter pagamento aprovado e entrega HTTP bem-sucedida enquanto o acesso permanece ausente | Caso sintético `INC-0001`, [regra](../backend/domain.py), [captura](screenshots/desktop-investigacao.png) |
| O console descobre e consulta ferramentas MCP para investigar | [Código do host](../backend/mcp_client.py), [rastro independente](../results/mcp-trace.json), [testes](../tests/test_mcp.py) |
| O modo agentivo consegue selecionar uma consulta de seguimento pelo conteúdo retornado | [Teste com provedor simulado](../tests/test_agent.py), [validação e limites](agent-validation.md) |
| As conclusões exibidas referenciam registros existentes | [Validação antes da publicação](../backend/investigation.py), [evidência aberta](screenshots/desktop-evidencia.png) |
| Reprocessamento exige autorização e verificação posterior | [Recuperação transacional](../backend/recovery.py), [dry run](screenshots/desktop-dry-run.png), [auditoria](screenshots/desktop-auditoria.png) |
| O sandbox bloqueia concessão sem pagamento, detecta mudança de estado e reverte falha de execução | [Testes de recuperação](../tests/test_recovery.py), [resultados por caso](../results/evaluation.json) |
| O console tem modo offline e indicação de insuficiência de dados | [Captura móvel](screenshots/mobile-informacao-insuficiente.png), [roteiro](demo-script.md) |
| Arquitetura, diferenciais e fronteira de confiança podem ser revisados | [Arquitetura](architecture.md), [diferenciação](competitive-differentiation.md), [auditoria](technical-audit.md), [segurança](security.md) |

## Resultados

| Medida | Fase 1 | Fase 2 |
|---|---:|---:|
| Testes automatizados aprovados | 23 | 38 |
| Classificações corretas em cada caminho determinístico | 34/34 | 34/34 |
| Leituras MCP na avaliação base | 122 | 122, das quais 121 bem-sucedidas e uma falha de domínio prevista |
| Investigações rastreáveis | 22/22 | 22/22 |
| Simulações que preservaram o estado | 22/22 | 22/22 |
| Planos inicialmente elegíveis | 15 | 15 |
| Recuperações verificadas | 13 | 13/13 recuperações esperadas |
| Bloqueios esperados | 2 controles após simulação informados | 9/9, sete no dry run e dois após aprovação |
| Efeitos sem autorização ou duplicados | 0 | 0/22 tentativas sem autorização e 0/13 repetições |
| Perguntas do conjunto reservado | — | 8/8 com observações necessárias no roteiro offline |

Os dois caminhos de classificação usam o mesmo motor. A taxa nova de recuperação usa só casos com desfecho de recuperação previsto. As duas intervenções adversas que ocorriam entre os 15 planos inicialmente elegíveis foram classificadas como bloqueios corretos. [Fase 1](../results/evaluation-phase1.json) · [Fase 2](../results/evaluation-summary.json) · [Conjunto reservado](../results/investigation-holdout.json)

## Comandos de reprodução

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1
.\.venv\Scripts\python.exe scripts/verify.py
.\.venv\Scripts\python.exe scripts/verify.py --isolated
.\.venv\Scripts\python.exe -m evaluation.mcp_probe
.\.venv\Scripts\python.exe scripts/package_source.py
```

O teste em Chrome pode ser repetido com o build local, Chrome instalado e Playwright Core disponível. Para preparar o módulo opcional, execute `npm --prefix .tools install --no-save playwright-core@1.58.2`. Em seguida, execute `node scripts/browser-check.cjs`. O script usa uma base nova e força o modo offline. A pasta de capturas reúne o resultado em desktop e mobile. [Capturas e cobertura](screenshots/README.md)

## Limites e pendências

O provedor real e a comparação com LLM foram deixados sem execução. Os testes do contrato do provedor usam mocks identificados. Para uma demonstração agentiva com provedor autorizado, é necessário configurar `LLM_API_KEY` e `LLM_MODEL` no próprio checkout. A autenticação e os dados pertencem ao sandbox local. O enunciado oficial e o formato definitivo da submissão ainda precisam ser conferidos. [Escopo frente ao desafio](challenge-compliance.md) · [Limitações](limitations.md)
