# Validação do modo agentivo

O modo determinístico consulta o inventário e executa as leituras de um roteiro fixo. O modo agentivo começa com uma reconciliação determinística. A cada turno, o provedor recebe a pergunta, os contratos de leitura ainda disponíveis, o escopo fixo do pedido e as observações produzidas até aquele ponto. Pode escolher uma próxima consulta ou concluir com referências.

O cliente valida nome, esquema descoberto, lista permitida e vínculo dos argumentos ao pedido. O servidor valida novamente o contrato. As conclusões exibidas são compostas de observações canônicas, selecionadas por chave e ID. A publicação revalida cada ID no SQLite por pedido e ferramenta. O agente pode explicitar insuficiência de dados. Registros externos brutos ficam na evidência e os textos desse conteúdo ficam fora do contexto do provedor.

| Limite padrão | Configuração |
|---|---|
| Cinco decisões de provedor | `ENTREFIO_AGENT_ITERATIONS`, de 1 a 10 |
| Cinco chamadas MCP na etapa agentiva, incluindo a reconciliação inicial | `ENTREFIO_AGENT_MCP_CALLS`, de 1 a 5 |
| Quatorze segundos na etapa agentiva | `ENTREFIO_AGENT_SECONDS`, de 1 a 30 |
| Cinco segundos por resposta do provedor | `ENTREFIO_AGENT_TURN_SECONDS`, de 0,1 a 15 |

No timeout, em decisões rejeitadas ou se o limite for atingido, a interface identifica a retomada determinística. O roteiro de fallback reaproveita as leituras válidas já realizadas. A rota limita investigações concorrentes e o total de investigações com provedor por minuto.

## Evidências executadas

- O teste `test_mock_http_adapter_selects_follow_up_after_observation_then_finishes` exercita o contrato do adaptador via `httpx.MockTransport`. Após observar o HTTP bem-sucedido, o mock consulta acesso, conclui com duas citações e deixa as demais ferramentas sem chamada. O transporte MCP desse teste é real.
- Os controles em [test_mcp.py](../tests/test_mcp.py) exercitam registros com instruções indevidas, referências inexistentes, ferramenta de escrita, ferramenta desconhecida, pedido fora do escopo, timeout, limite de iteração e restauração concorrente. Nenhum deles mede capacidade de um modelo.
- O conjunto reservado em [holdout.json](../evaluation/holdout.json) contém oito perguntas e valores esperados. O [resultado bruto](../results/investigation-holdout.json) inclui as observações e o resultado de cada caso. A cobertura offline mede disponibilidade factual pelo roteiro completo.
- Os caminhos com LLM estático e agentivo estão habilitados apenas com credenciais e consentimento explícito na avaliação via `--with-llm`. O conjunto reservado entregue corresponde à execução offline. A comparação de qualidade de modelos continua pendente.

## Decisões observadas na RC4

Na CLI, o objetivo pediu comparar webhook e acesso. Após a reconciliação inicial obrigatória, o modelo escolheu get_delivery_events e observou entrega aceita. No turno seguinte recebeu essa observação e escolheu get_destination_state. O destino informou falha e acesso ausente. O modelo ainda consultou o pagamento e então encerrou citando quatro fatos. A ordem e o conteúdo recebido são observáveis. O rastro não revela um raciocínio privado nem prova causalidade contrafactual.

Para essa pergunta, duas das três leituras escolhidas correspondem diretamente às dimensões solicitadas e ambas foram obtidas. A terceira foi suplementar. Os quatro fatos citados remetem às leituras desta sessão. O host constrói os valores a partir de dados canônicos, verifica vínculo de pedido e ferramenta, compara o payload persistido e revalida geração e snapshot antes de gravar. O console identifica relatórios anteriores a uma mudança de estado. A classificação da divergência continua pertencendo às regras. [Rastro bruto](../results/rc4-agent.json)

O primeiro ensaio não terminou em modo agentivo. A RC4 observou uma conclusão aceita em duas tentativas remotas no mesmo caso, com alteração de prompt e teto de saída entre elas. Essa fração descreve as tentativas de integração, sem estimar taxa de acerto do modelo. A rodada comparativa no conjunto reservado não foi executada. [Custos de chamadas, tokens e tempos](provider-validation.md)
