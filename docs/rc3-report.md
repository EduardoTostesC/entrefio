# RC3 • comprovação do agente e preparação da entrega

## Execução observada

Em 27/11/2026, evaluation.provider_check encontrou a URL autorizada e nenhuma chave local em LLM_API_KEY. O modelo configurado foi baidu/ernie-5.5-flash-preview:free. Nenhum modelo foi servido nesta fase. Autenticação, retorno JSON da API, identificador efetivo, tokens, latência de inferência e seleção remota de ferramentas seguem sem medição. Não houve erro remoto que justificasse alterar max_completion_tokens para max_tokens. O catálogo anteriormente coletado anuncia max_tokens para o modelo fixo. [Resultado local](../results/provider-final.json) · [Catálogo](../results/openrouter-catalog.json)

A CLI de diagnóstico do provedor existente estava limitada a um incidente e a uma pergunta de teste. A nova entrada backend.cli atende pedidos e perguntas livres e lista os contratos MCP. Reutiliza Store, connect, investigate_order, ChatProvider e os limites do núcleo. A mudança no site se restringiu ao identificador da versão. [Comandos e exemplos](../submission/README.md)

As exportações A, B e C vieram de um diretório com o backend Python, sem frontend instalado nem servidor web nesse ambiente. Os três relatórios começaram em modo determinístico, com zero chamadas ao provedor. O caso A detectou falha de processamento, B identificou acesso com pagamento pendente e C reconheceu falta de leitura do destino. O teste adicional inicia subprocessos independentes, consulta os contratos e verifica a rastreabilidade das respostas. [Evidências](../submission/claims-and-evidence.md)

## Orçamento e próximo experimento

| Medida | Valor ou condição |
|---|---|
| Consumido neste checkout | 1 de 10, referente à consulta anterior de catálogo. Nesta fase, 0 chamadas HTTP ao provedor. |
| Restante no contador local | 9 requisições. Esse valor não mede o saldo da conta OpenRouter. |
| Validação mínima ao vivo | Até 7 requisições: uma consulta ao catálogo, um ping e até cinco decisões sobre INC-0001. Sem repetição automática. |
| Uma rodada reservada | Oito perguntas × uma resposta estática, mais até cinco decisões agentivas por pergunta. Faixa teórica com respostas completas de 16 a 48 requisições de inferência. |
| Cota da conta | Desconhecida sem autenticação. A referência informada no projeto é 20 requisições/minuto e 50/dia. Outros usos da conta e a disponibilidade do modelo podem reduzir a capacidade. |

Quando uma chave gratuita estiver configurada no backend, execute `python -m evaluation.provider_check --live --output results/provider-live.json` no ambiente virtual. Confira o modelo realmente retornado, os campos do JSON, as evidências e as decisões após cada observação. Também é possível usar `python -m backend.cli investigate PED-0001 "Compare transporte e acesso." --live` para uma investigação individual. O saldo é compartilhado, portanto escolha o procedimento de validação antes de repetir uma investigação. Um fallback aparece no relatório como modo determinístico com motivo.

Para uma rodada completa, primeiro confira a cota efetiva, reserve capacidade para o pior caso e obtenha autorização específica para ampliar o limite local. Execute uma única rodada sequencial com modelo fixo e orçamento de tempo registrado. Em 429, respeite Retry-After e registre a falha. A avaliação offline pode ser repetida sem consumo de cota. [Limites do serviço](https://openrouter.ai/docs/api/reference/limits) · [Avaliação](../evaluation/run.py)

## Auditoria e entrega

Os 41 testes existentes e o novo teste da CLI passaram, totalizando 42, com um aviso de depreciação da Starlette. O verificador também executa pip check, npm ci, TypeScript, Vite, avaliação offline e o fluxo real em Chrome. O escopo inclui autorização humana, revalidação de estado, rollback, idempotência e reconsulta. O relatório de verificação externo em release identifica o ZIP exato testado. As versões RC1 e RC2 ficam preservadas no checkout.

Para apresentação, abra a [pasta de submissão](../submission/README.md), a [matriz de evidências](../submission/claims-and-evidence.md) e o [roteiro do vídeo](../submission/video-3min.md). A release é local. Continuam pendentes a validação autenticada e o cotejo com o enunciado oficial.
