# Entrevista técnica • Entrefio

Use o pedido PED-0001 para conduzir a conversa. Peça ao avaliador que escolha uma afirmação da interface e acompanhe a referência até a observação correspondente.

## Do problema ao diagnóstico

1. **Qual problema empresarial motivou o protótipo?** Em uma venda digital, o pagamento pode ser aprovado antes da entrega do acesso. Quem atende o comprador precisa descobrir em que etapa a entrega parou e se existe uma intervenção segura. O caso é sintético. [Contexto](business-context.md)
2. **O que exatamente o HTTP 200 demonstra?** Uma tentativa de entrega recebeu confirmação de transporte. Para descobrir se o produto foi liberado, consulte o processamento e o acesso registrados no destino. [Regra](../backend/domain.py)
3. **Por que separar cinco estados?** A origem identifica o pedido, o pagamento indica elegibilidade, o transporte registra tentativas, o processamento registra o resultado interno e o acesso representa o efeito para o comprador. Alterar uma camada por vez permite testar divergências. [Esquema](../backend/schema.sql)
4. **Como funciona uma investigação completa?** O console abre um incidente pela API. O host reconcilia o pedido, consulta ferramentas, valida evidências e devolve o diagnóstico. O operador pode então simular, aprovar, executar e pedir nova verificação. [API](../backend/api.py)
5. **Como evitar um alarme precoce?** O motor considera uma janela de tolerância para trabalho assíncrono. A avaliação usa 300 segundos. Um pedido ainda dentro da janela pode ficar pendente. [Motor](../backend/domain.py)
6. **E se faltar um registro?** O relatório explicita a informação ausente. Sem leitura suficiente para confirmar a intervenção, o operador precisa investigar o destino. [Investigação](../backend/investigation.py)

## Arquitetura e protocolo

7. **Quem é o host?** O backend organiza a investigação, concede o conjunto permitido de ferramentas e verifica a resposta. A interface apresenta esse resultado. [Investigação](../backend/investigation.py)
8. **Qual é o papel do cliente?** O cliente Python abre uma sessão do SDK oficial, descobre contratos e solicita a execução de uma ferramenta com argumentos vinculados ao escopo. [Cliente](../backend/mcp_client.py)
9. **Onde está o servidor MCP?** Um processo Python executa FastMCP e expõe oito ferramentas tipadas. O serviço consulta o sandbox local. [Servidor](../backend/mcp_server.py)
10. **Por que usar MCP se já existe HTTP?** A API HTTP atende a interface e o fluxo de operação. O MCP oferece ao host descoberta e invocação padronizadas de ferramentas, com esquemas de entrada e saída inspecionáveis. [Contratos](mcp-integration.md)
11. **Como JSON-RPC associa pedido e resposta?** Cliente e servidor repetem o mesmo id na solicitação e no resultado. A notificação de inicialização concluída segue sem id ou resposta. [Tráfego capturado](../results/mcp-trace.json)
12. **Por que stdio?** O host inicia o subprocesso e troca mensagens pelos canais de entrada e saída. Esse transporte atende ao sandbox local sem abrir outra porta de rede. [Cliente](../backend/mcp_client.py)
13. **Como verificar interoperabilidade?** A sonda independente escreve JSON-RPC diretamente no subprocesso, lista ferramentas e valida uma resposta estruturada. Esse ensaio complementa os testes que usam o cliente do SDK. [Sonda](../evaluation/mcp_probe.py)
14. **O que acontece se o argumento for inválido?** O host verifica esquema e escopo. A sonda também envia um identificador malformado diretamente ao servidor e registra a rejeição. [Rastro](../results/mcp-trace.json)
15. **Por que um erro de domínio pode ter resposta MCP válida?** O servidor conseguiu executar a ferramenta e explicar que o destino estava indisponível. O envelope contém uma evidência e o campo de domínio `ok=false`. [Rastro](../results/mcp-trace.json)

## Agente e autoridade

16. **Que decisão cabe ao modelo?** Escolher a próxima leitura ou encerrar com citações. A reconciliação inicial e as regras de elegibilidade pertencem ao host e ao domínio. [Ciclo](../backend/agent.py)
17. **Como explicar uma consulta de seguimento?** Após observar o recebimento HTTP, uma consulta ao destino distingue falha de processamento de acesso concedido. Um teste com provedor simulado exercita essa sequência sobre MCP real. [Testes](../tests/test_mcp.py)
18. **Uma citação pode apontar para outro pedido?** O host verifica a associação entre chave e evidência e confirma no SQLite o vínculo entre ID, ferramenta e pedido antes de publicar. [Investigação](../backend/investigation.py)
19. **Como lidar com prompt injection?** O provedor recebe fatos estruturados. Texto bruto do registro permanece fora desse contexto. A lista de leituras e a validação dos argumentos limitam o que uma decisão pode executar. [Controles](../backend/agent.py)
20. **O que aparece se o provedor falhar?** O host registra o motivo, completa as leituras pelo roteiro offline e devolve o modo efetivo junto ao diagnóstico. [Interface](../frontend/src/workspace.tsx)
21. **Por que limitar o ciclo?** Cada turno pode consumir tempo e tokens. O host limita decisões, chamadas MCP e duração e encerra a etapa quando o orçamento se esgota. [Limites](agent-validation.md)

## Recuperação e integridade

22. **O dry run grava alguma coisa?** Grava um plano com estado atual, previsto, condições e impressão digital do pedido. O acesso e o processamento do pedido permanecem iguais durante a simulação. [Recuperação](../backend/recovery.py)
23. **Quem aprova e por quanto tempo?** O operador autenticado autoriza um plano específico. A aprovação expira após dez minutos e o executor verifica seu vínculo com o pedido. [Aprovação](../backend/recovery.py)
24. **E se o pagamento mudar depois da aprovação?** O executor relê o estado e compara seu hash ao do plano. Uma alteração invalida o plano antes do reprocessamento. [Controle de estado](../backend/recovery.py)
25. **Como a idempotência é observada?** Uma repetição autorizada do plano encontra a execução anterior. O teste compara o efeito após a repetição e o identificador da execução. [Testes](../tests/test_recovery.py)
26. **Como o SQLite trata concorrência?** A transação de escrita usa BEGIN IMMEDIATE. Validações e atualização acontecem sob a mesma transação, evitando que dois escritores intervenham entre a conferência e a escrita. [Transações](../backend/store.py)
27. **O que acontece se a execução falhar pela metade?** Um cenário injeta falha após inserir a tentativa. O rollback reverte a escrita parcial. Compare o snapshot antes e depois da tentativa. [Executor](../backend/recovery.py)
28. **Quando o incidente é resolvido?** A execução deixa o incidente aguardando verificação. Uma nova reconciliação confirma consistência e o backend registra a resolução. [Verificação](../backend/recovery.py)
29. **Como auditar a intervenção?** Procure no histórico os eventos de aprovação, execução e verificação associados ao pedido. O plano e a execução permitem reconstruir a sequência. [Auditoria visual](screenshots/desktop-auditoria.png)

## Defesa dos resultados

30. **O que mede 34/34?** Coincidência entre estado e categoria e os rótulos predefinidos em 34 casos sintéticos. Os caminhos direto e MCP compartilham a regra. [Metodologia](methodology.md)
31. **Por que 13 recuperações e nove bloqueios?** Treze casos exigiam correção confirmada. Sete deveriam parar no plano e dois depois, por alteração de estado ou falha transacional controlada. [Resultados](../results/evaluation-summary.json)
32. **O que mede 8/8?** Cobertura dos campos exigidos em oito perguntas pelo roteiro completo. As respostas são observações canônicas. Fluência, produtividade humana e superioridade do modelo exigem outros ensaios. [Conjunto reservado](../evaluation/holdout.json)
33. **Qual seria o próximo experimento?** Com autorização de custo, comparar contexto estático e seleção iterativa no mesmo conjunto congelado. Examinar quando uma segunda leitura trouxe evidência necessária e quantos turnos custou. [Protocolo](final-report.md)
34. **O que faltaria para operação real?** Validar conectores, concorrência distribuída, identidade dos operadores e valor para usuários reais em um ambiente autorizado. O banco e os destinos atuais são locais e sintéticos. [Limitações](limitations.md)

## Como defender o ensaio real

**O que foi decidido pelo modelo?** Em backend/agent.py, decide apresenta os contratos restantes e o catálogo de fatos. Na execução remota, o ERNIE escolheu consultar o destino depois de receber a observação do transporte. Em seguida consultou pagamento e concluiu. Mostre as decisões e as citações em [rc4-agent.json](../results/rc4-agent.json).

**Como mostrar que um ID válido, sozinho, é insuficiente?** select_claims exige uma chave de fato compatível com o ID. Em investigate_order, o host confirma o pedido, a ferramenta, o conteúdo persistido e a geração. O teste test_changed_payload_rejects_an_otherwise_valid_evidence_id altera o conteúdo mantendo o ID. O relatório é rejeitado. [Teste](../tests/test_mcp.py)

**Como repetir sem site?** backend.cli inicializa o sandbox e reutiliza investigate_order e connect. O comando tools inicia o subprocesso e lista os esquemas. A opção --summary mostra o modo e os IDs no terminal, enquanto --output preserva o JSON. [CLI](../backend/cli.py)

**Quando reconhecer uma falha?** HTTP 200 do provedor comprova a resposta HTTP. O sucesso agentivo requer decisão aceita, consulta pertinente, observação subsequente e conclusão sustentada. A primeira tentativa remota e o ensaio local mostram por que essa distinção importa. [Validação](provider-validation.md)
