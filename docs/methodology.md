# Metodologia experimental

Os 34 casos históricos usam dez cenários com três sementes e quatro controles adversos. Os estados, categorias e desfechos de recuperação esperados estão em tabelas explícitas. O diagnóstico do motor não é usado como rótulo. As sementes reproduzem valores e idades relativas. IDs, horários absolutos e latência variam. [Casos e execução](../evaluation/run.py)

| Grupo | Medidas e denominadores |
|---|---|
| A · Motor determinístico | Acerto simultâneo de estado e categoria em todos os casos. Precisão e recall usam abertura de incidente, incluindo estados indeterminados. Falsos positivos usam os negativos previstos e falsos negativos os positivos previstos. |
| B · Integração MCP | Inicialização, oito contratos, aceitação e falhas controladas no cliente independente. Taxa de sucesso usa todas as leituras tentadas no conjunto de 34 casos. Rastreabilidade usa investigações executadas. Compara classificação direta à devolvida por MCP. |
| C · Investigação | Oito perguntas reservadas, com chaves e valores esperados predefinidos. Completude depende de observar todos os campos solicitados. O ensaio mede reconhecimento de dados ausentes, restrições, correspondência da afirmação à observação, ferramentas relevantes, tempo e chamadas. Tokens e custo aparecem apenas quando medidos e com preço configurado. |

### Comparação investigativa com LLM

No conjunto reservado, o roteiro determinístico recupera todas as observações primárias. O LLM estático recebe o catálogo completo da mesma operação antes de responder. O modo agentivo vê o diagnóstico determinístico, decide quais leituras executar e recebe apenas os fatos dessas respostas. Ambos os modelos recebem a mesma pergunta e selecionam citações pelo mesmo esquema de conclusão. O texto livre do log fica fora de ambos. A comparação testa a seleção de informação e a cobertura das solicitações. Uma eventual diferença pode refletir acesso ao catálogo, seleção, prompt ou modelo. [Casos reservados](../evaluation/holdout.json)

Para obter custo estimado em dólares na execução opcional, configure `LLM_INPUT_USD_PER_MILLION` e `LLM_OUTPUT_USD_PER_MILLION`. O resumo usa a quantidade de tokens devolvida pelo provedor. O tempo computacional é medido com relógio monotônico.

### Recuperação

O denominador das recuperações é o conjunto com desfecho esperado de verificação. Bloqueio de plano, mudança de estado e falha transacional pertencem aos controles. Os casos sem incidente quando o roteiro previa recuperação continuam no denominador. O ensaio mede preservação de estado, bloqueio sem aprovação, repetição com a mesma execução e confirmação por nova consulta. Os denominadores aparecem em cada objeto do JSON.

A taxa de classificação dos dois caminhos compartilha a mesma lógica de regras. A amostra sintética pequena e a ausência de avaliação com LLM real limitam a generalização. [Resumo](../results/evaluation-summary.json) · [Resultados dos 34 casos](../results/evaluation.json) · [Resultados do conjunto reservado](../results/investigation-holdout.json)
