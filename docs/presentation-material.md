# Entrefio • material para apresentação

A apresentação da RC4 incorpora o rastro do modelo real e o primeiro ensaio com fallback. [Nove telas para apresentação](../submission/apresentacao.md) · [Vídeo de três minutos](../submission/video-3min.md)

Um comprador pagou, o webhook retornou HTTP 200 e o acesso continua ausente. O Entrefio permite localizar essa divergência, abrir a evidência que a sustenta e experimentar uma recuperação sob aprovação humana. O cenário foi construído para a proposta independente ao estágio YouShop 2027.

## Demonstração offline em três minutos

Após a instalação pelo README, use uma base de demonstração recém-inicializada e o modo determinístico. Informe a chave local do operador no console antes da apresentação.

| Tempo | Ação na tela | O que explicar |
|---|---|---|
| 0:00–0:25 | Abra **INC-0001** no dashboard e acompanhe a linha do tempo. | O pedido foi pago e o webhook recebeu 200. O comprador ainda está sem acesso. |
| 0:25–1:05 | Execute a investigação, mostre as chamadas MCP e abra a evidência do destino. | Transporte e processamento têm registros independentes. O ID liga o diagnóstico à observação. |
| 1:05–1:35 | Abra **Recuperação** e simule. Compare estado atual e previsto, marque a autorização e aprove. | O dry run registra um plano. Só o operador pode aprovar sua execução. |
| 1:35–2:05 | Execute a recuperação e clique em **Verificar resultado**. | O incidente só fecha quando uma nova leitura confirma a consistência. |
| 2:05–2:40 | Abra **INC-0002**, investigue e simule. Mostre o motivo do bloqueio. | Com acesso sem pagamento, reprocessar não é uma correção elegível. O estado permanece preservado. |
| 2:40–3:00 | Abra **Auditoria** e localize aprovação, execução e verificação do primeiro caso. | O avaliador consegue seguir quem autorizou o plano e qual evidência encerrou o incidente. |

## Implementação e viabilidade

React apresenta o fluxo ao operador. FastAPI coordena o cliente MCP, que abre um processo FastMCP por stdio. O servidor consulta registros sintéticos em SQLite. As regras reconciliam cinco dimensões independentes. O agente opcional escolhe leituras e cita observações. O backend mantém a autoridade sobre aprovação, reprocessamento e verificação. A demonstração instalada funciona em um computador local com o provedor desligado. [Instalação](../README.md) · [Arquitetura](architecture.md)

## Evidência técnica em um minuto

Abra o JSON de tráfego e siga as entradas na ordem. A primeira troca negocia a sessão em `initialize`. A notificação seguinte confirma a inicialização. Em `tools/list`, expanda as oito ferramentas e seus esquemas. Localize a chamada a `reconcile_transaction` com `order_id=PED-0001`. Na resposta, mostre `structuredContent.data.category`, `correlation_id` e `evidence_id`. Compare a rejeição do argumento malformado com a última consulta ao destino indisponível, que devolve um erro de domínio 503 com evidência. Ao fechar stdin, a sonda aguarda o processo e registra sua saída em `checks.process_exit_code`. [Rastro real](../results/mcp-trace.json) · [Oito contratos](mcp-integration.md)

## Resultados observados e leitura dos indicadores

| Indicador | Leitura para o avaliador |
|---|---|
| 34/34 classificações | Acerto conjunto de estado e categoria contra expectativas sintéticas. |
| 121/122 leituras MCP | Uma ferramenta relatou indisponibilidade esperada do destino. |
| 22/22 investigações rastreáveis | Cada investigação desse grupo produziu vínculos verificáveis com evidências. |
| 22/22 simulações | Os snapshots operacionais antes e depois coincidiram. |
| 13/13 recuperações e 9/9 bloqueios | Denominadores distintos conforme o desfecho previsto. |
| 0/22 efeitos sem aprovação e 0/13 duplicações | Controles experimentais nas tentativas de execução e de repetição. |
| 8/8 perguntas offline completas | O roteiro cobriu os campos esperados. Em 2/2 casos reconheceu insuficiência. |

[Dados por caso](../results/evaluation.json) · [Perguntas e respostas avaliadas](../results/investigation-holdout.json)

## Impacto potencial e trabalho futuro

A hipótese empresarial é que evidências correlacionadas ajudem o atendimento a explicar o atraso e a equipe técnica a decidir quando reprocessar. Para testá-la, seria preciso observar operadores resolvendo casos equivalentes, registrar tempo e erros e obter dados autorizados. A oportunidade específica do agente é consultar o destino após uma observação ambígua e evitar leituras irrelevantes. A vantagem sobre o roteiro completo permanece uma pergunta experimental. Outros passos seriam validar conectores reais e confrontar a proposta com o enunciado oficial quando disponível.

## Capturas para apresentação

Use a [visão operacional](screenshots/desktop-visao-operacional.png), a [linha do tempo e investigação](screenshots/desktop-investigacao.png) e a [evidência aberta](screenshots/desktop-evidencia.png) para explicar o diagnóstico. Mostre [simulação](screenshots/desktop-dry-run.png), [aprovação](screenshots/desktop-aprovacao.png) e [resultado verificado](screenshots/desktop-recuperacao-verificada.png) em sequência. Conclua com o [bloqueio](screenshots/desktop-plano-bloqueado.png) e a [auditoria](screenshots/desktop-auditoria.png).
