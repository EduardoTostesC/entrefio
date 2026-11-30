# Auditoria técnica

A revisão partiu do código e da saída bruta da primeira fase. Foram examinados os módulos de persistência, regras, recuperação, MCP, agente e API, os testes e a avaliação, os scripts e o console. A auditoria trata do sandbox local. A conta do sistema operacional com escrita no SQLite faz parte da fronteira de confiança.

| Gravidade | Achado | Tratamento |
|---|---|---|
| Alta | O provedor via os contratos das ferramentas, mas só podia alterar a ordem de quatro leituras obrigatórias. Uma síntese textual podia citar um ID válido e acrescentar um fato sem respaldo. | Ciclo com decisões após cada resposta MCP. A resposta exibida escolhe afirmações canônicas com evidência persistida. |
| Alta | Uma investigação mantinha o bloqueio dos comandos da API durante chamadas externas. Entre processos, restaurar o sandbox podia recriar os IDs fixos e invalidar as evidências coletadas durante a investigação. | Isolar as investigações dos comandos de recuperação, limitar a simultaneidade e vincular leitura e publicação à geração do sandbox. |
| Alta | A janela assíncrona podia ocultar um estado conflitante. Uma regressão após verificação também deixava o incidente registrado como resolvido. | Priorizar conflitos sobre tolerância e reabrir divergências que retornam, com auditoria. |
| Média | Dois planos do mesmo incidente podiam manter autorizações simultâneas. A prova expirada ainda retornava a execução em uma repetição. | Uma aprovação nova substitui a anterior para o incidente. A validade é verificada antes do retorno idempotente. |
| Média | O host verificava o nome em uma lista permitida, mas delegava integralmente a validação dos argumentos ao servidor. Falhas de conexão e de contrato tinham pouca distinção observável. | Validar esquema descoberto e escopo no host, publicar resultados por etapa e exercitar indisponibilidade e fechamento. |
| Média | A taxa `13/15` misturava recuperações esperadas com dois bloqueios esperados. A avaliação usava a abertura do próprio incidente para decidir se exercitaria a recuperação. | Fixar expectativas e denominadores antes do ensaio. Contabilizar ausências, bloqueios e preservação separadamente. |
| Média | A comparação anterior rodava um LLM estático apenas sob configuração opcional, enquanto o caminho MCP permanecia determinístico. | Medir separadamente regras, transporte e comportamento agentivo. Comparação com LLM real optativa, com o mesmo conjunto reservado e critérios. |
| Média | A atualização da interface não distinguia falha de carga de lista vazia. A navegação por evidência mantinha o foco em uma área desmontada. | Mostrar estados de carga e erro e levar o foco ao registro selecionado. Exibir modo configurado e modo efetivo do relatório. |
| Média | Uma extração isolada no Windows podia usar o alias curto de `TEMP`, enquanto o Vite resolvia a entrada com o caminho longo. A diferença interrompia o build do pacote. | Resolver a pasta temporária e a raiz do Vite para o caminho real antes do build. |
| Baixa | A auditoria da primeira fase registrava sucesso do build e uma sessão em navegador, sem capturas versionáveis ou procedimento único de verificação. | Entregar verificador e registrar capturas reais em resoluções desktop e móvel. |

Nenhum caminho crítico de mutação sem autorização foi identificado no escopo local analisado. A confirmação independente inclui verificações de aprovação, concorrência, restauração e falhas. O protótipo continua usando um único operador por instalação. O pacote de código é uma entrega técnica preliminar.
