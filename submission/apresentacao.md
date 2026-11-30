# Entrefio • apresentação executiva em nove telas

Proposta independente para o Programa de Estágio YouShop 2027. A duração e o formato final dependem do enunciado oficial.

| Tela | Mensagem para o slide | Visual e nota de fala |
|---|---|---|
| 1. Entrefio | Um agente para investigar a entrega de uma compra digital. | Use a [visão operacional](screenshots/visao.png). Abra com a pergunta do comprador: “Paguei. Por que o acesso não chegou?” |
| 2. O problema entre sistemas | Um webhook pode receber HTTP 200 enquanto o processamento falha. | Desenhe pedido → pagamento → transporte → processamento → acesso. Aponte onde termina a evidência do HTTP. |
| 3. Oportunidade de operação | O operador precisa identificar o pedido afetado, reunir evidências e decidir se há uma intervenção segura. | Mostre as cinco dimensões de PED-0001. Valor bruto em revisão é exposição operacional. Não foi medido prejuízo ou tempo economizado. |
| 4. Como o agente investiga | O modelo lê o objetivo e as observações, escolhe uma ferramenta permitida ou encerra com citações. | Desenhe o ciclo pergunta → leitura MCP → observação → decisão. O host fixa o pedido e valida argumentos. |
| 5. Uma execução real | O ERNIE gratuito consultou entrega, destino e pagamento. Quatro turnos terminaram em conclusão sustentada. | Abra a [captura da investigação real](screenshots/agentivo-real.png) e as referências do [relatório](../results/rc4-agent.json). Identifique a captura como registro de uma sessão anterior. |
| 6. Arquitetura | CLI e console utilizam o mesmo núcleo Python. Um subprocesso expõe oito ferramentas MCP via stdio. | Mostre CLI/console → host → cliente MCP → servidor → SQLite. A seleção cabe ao modelo; o contrato e a execução da ferramenta cabem ao servidor. |
| 7. Recuperação supervisionada | O operador aprova um plano específico. O backend revalida e uma nova leitura verifica o resultado. | Compare [recuperação verificada](screenshots/verificacao.png) e [bloqueio sem pagamento](screenshots/bloqueio.png). Destaque o estado entre execução e verificação. |
| 8. Resultados observados | 34/34 classificações pelas regras, 13/13 correções previstas verificadas e 9/9 bloqueios esperados. | Apresente separadamente o resultado do modelo: uma investigação remota bem-sucedida após uma tentativa com fallback. [Resultados experimentais](../results/evaluation-summary.json) |
| 9. Viabilidade e limites | O sandbox instalado funciona offline. A chamada remota é opcional e tem orçamento compartilhado. | Conclua abrindo a [matriz de evidências](claims-and-evidence.md). Faltam a comparação controlada A/B/C e validações com operadores e sistemas autorizados para estimar impacto real. |
