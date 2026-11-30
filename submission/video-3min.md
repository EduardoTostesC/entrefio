# Vídeo de demonstração • 3 minutos

Prepare uma base nova e o terminal com a CLI instalada. Carregue a chave de operador fora da gravação. Inicie no pedido PED-0001. Os arquivos JSON abaixo também permitem repetir a exposição sem acesso à internet.

| Tempo | Tela ou ação | Narração sugerida |
|---|---|---|
| 0:00–0:25 | Mostrar a jornada do pedido e apontar pagamento, HTTP 200 e acesso ausente. | “O pagamento foi aprovado e o destino recebeu o evento. O comprador ainda não tem acesso. Precisamos localizar a divergência antes de intervir.” |
| 0:25–0:55 | No terminal executar tools e a investigação A. Mostrar o rastro gravado em results/rc4-agent.json, mode, calls e a referência de access_state. | “O cliente descobriu oito ferramentas. No rastro gravado da CLI, o ERNIE consultou a entrega, recebeu HTTP 200, consultou o destino e encontrou acesso ausente. A última decisão cita essas duas evidências. O terminal usa o mesmo núcleo do console.” |
| 0:55–1:20 | No console executar a investigação do mesmo pedido e abrir sua própria referência de destino. | “Cada execução recebe seus próprios IDs. Este registro confirma o acesso ausente. O HTTP 200 continua sendo a evidência da entrega da mensagem.” |
| 1:20–1:55 | Simular no caso A, conferir estado atual e previsto, aprovar, executar e verificar. | “O operador autoriza um plano específico. O reprocessamento deixa o incidente aguardando verificação. Só depois de reler o destino o backend confirma a resolução.” |
| 1:55–2:20 | Em INC-0002, simular e abrir o motivo do bloqueio. | “Aqui já há acesso e o pagamento continua pendente. Reprocessar não é elegível. O sandbox preserva o estado.” |
| 2:20–2:40 | Abrir a investigação C, mostrar destination_available e insufficient. | “O destino está sem leitura. Não é possível concluir se houve concessão de acesso.” |
| 2:40–3:00 | Mostrar a auditoria e encerrar na matriz de evidências. | “O laboratório reproduziu 13 recuperações e nove bloqueios esperados. O modelo real concluiu uma investigação sem fallback. A primeira tentativa precisou do roteiro offline. O conjunto reservado ainda aguarda uma comparação com LLM.” |
