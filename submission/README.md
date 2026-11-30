# Entrefio • apresentação técnica

Um comprador paga, o webhook recebe HTTP 200 e o produto continua inacessível. No Entrefio, o avaliador consegue abrir o registro do pagamento, conferir a tentativa de entrega e consultar o estado de acesso do mesmo pedido. A proposta é ajudar uma equipe de operação a decidir quando há evidência suficiente para intervir. O sandbox reproduz esse problema com dados sintéticos. Não há medição de economia, produtividade ou incidência na YouShop.

## O que executa cada parte

| Parte | Responsabilidade | Como observar |
|---|---|---|
| Host e agente de investigação | Receber a pergunta, reconciliar o pedido e organizar observações por ID. Quando há LLM, oferecer ferramentas de leitura e aceitar a próxima consulta ou conclusão somente após validar escopo e citações. | O relatório exporta modo efetivo, chamadas, fatos, hipóteses, dados ausentes e decisões públicas. |
| Servidor MCP | Publicar oito contratos no SDK oficial, validar argumentos e devolver dados estruturados. O cliente negocia a sessão por stdio. | Execute o comando tools e confira os esquemas. Cada chamada observada tem identificação da ferramenta e evidência. |
| React e FastAPI | Apresentar a jornada e mediar ações do operador. A CLI Python também acessa o núcleo de investigação diretamente, sem navegador, Node ou servidor HTTP da aplicação. | Compare o pedido exibido no console com a exportação da CLI. |
| Motor de regras e executor | Definir elegibilidade, vincular aprovação ao plano, proteger contra mudança de estado e verificar o resultado da única correção permitida, o reprocessamento no sandbox. | No caso B, a simulação encontra pagamento pendente e bloqueia o plano. |

O diferencial demonstrável é poder percorrer a cadeia **observação → evidência → plano → autorização → reconsulta**, inclusive quando o resultado correto é interromper a recuperação. A CLI também executou uma investigação com um modelo real. O relatório conserva cada chamada, sua duração e as referências usadas na conclusão. [Execução agentiva](../results/rc4-agent.json)

## Reproduzir no terminal

No Windows, abra PowerShell na raiz do pacote extraído. A instalação inicial abaixo atende à CLI com Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.cli --db data/demo-cli.sqlite tools
.\.venv\Scripts\python.exe -m backend.cli --db data/demo-cli.sqlite --output resultados/A.json investigate PED-0001 "Compare pagamento, recebimento HTTP e acesso."
.\.venv\Scripts\python.exe -m backend.cli --db data/demo-cli.sqlite --output resultados/B.json investigate PED-0002 "O pagamento permite reprocessar este pedido?"
.\.venv\Scripts\python.exe -m backend.cli --db data/demo-cli.sqlite --output resultados/C.json investigate PED-0007 "Existe evidência suficiente sobre o acesso no destino?"
```

O primeiro uso cria o banco sintético se o caminho estiver livre. A CLI imprime JSON e pode salvar a mesma resposta com --output. Consulte facts, calls, evidence_ids, insufficient e mode. Um pedido indeterminado é um resultado válido de investigação. Para operar a interface com aprovação e execução, use os scripts de instalação e inicialização do [README principal](../README.md).

## Resultados e limites

A avaliação determinística acertou estado e categoria em 34/34 casos. A integração registrou 121/122 leituras bem-sucedidas e uma falha de domínio esperada. As 13 recuperações esperadas foram verificadas e os nove controles produziram bloqueio. O conjunto reservado tem oito perguntas, todas cobertas pelo roteiro offline. Os critérios e os casos foram mantidos. [Resultados brutos](../results/evaluation.json) · [Perguntas reservadas](../evaluation/holdout.json)

O núcleo executou os três casos em uma cópia com apenas o backend, sem diretório frontend e sem iniciar serviço web. O modo foi determinístico desde o início. Na RC4, uma execução separada com o modelo gratuito ERNIE concluiu o caso A sem fallback. Uma primeira tentativa remota e o ensaio com Gemma local terminaram em modo offline. A proposta é independente e o enunciado oficial segue pendente. [Comparação dos ensaios](../docs/provider-validation.md) · [Configuração](../docs/provider-configuration.md)

Para avaliação executiva, abra a [apresentação em nove telas](apresentacao.md). Para avaliação técnica, consulte o [rastro agentivo](../results/rc4-agent.json), a [integração MCP](../docs/mcp-integration.md) e a [metodologia](../docs/methodology.md).

Para a apresentação, comece pelo [roteiro de três minutos](video-3min.md). Use a [matriz de afirmações](claims-and-evidence.md) para localizar os dados de cada demonstração e o [guia técnico](../docs/interview-guide.md) para aprofundar decisões de arquitetura.
