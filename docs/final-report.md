# Relatório final • Entrefio v1.0.0-rc1

Registro histórico da RC1. As evidências originais estão no ZIP preservado dessa versão. Para a configuração atual de provedor e os resultados do redesign, consulte o [relatório da RC2](rc2-report.md).

Candidata local de 26/11/2026 para demonstração de investigação e recuperação em sandbox. O enunciado oficial segue pendente. O código do produto manteve a fronteira entre leitura, aprovação humana, reprocessamento e verificação. A alteração no adaptador contabiliza tentativas HTTP para a avaliação.

## Congelamento e auditoria

O repositório ainda não tinha commit. Antes das alterações, foi criado o snapshot local `.tools/phase3-freeze-20261126231653/phase2.zip` com o estado Git ao lado. SHA-256 do snapshot: `5996ab84ef3e82b650055d5ad994ffe608fb8901031dda2ea0981c76e6c6668a`. O conjunto reservado tem o mesmo conteúdo byte a byte nas fases 2 e 3. SHA-256: `09841d99548cfbb9e8a59778630720a7557fe3cc27277276b2ef1a9021c4183b`.

Os rótulos estão nas tabelas CASES/SPECIAL e no arquivo reservado antes da execução. A pergunta e as observações são enviadas ao provedor, enquanto os campos esperados ficam no avaliador. O conjunto é público neste pacote e serve para regressão local. As 34 linhas incluem sementes repetidas dos mesmos cenários. O roteiro offline retorna o catálogo de fatos, e o indicador de completude confere campos e valores. As afirmações avaliadas são canônicas. Uma prova de qualidade em texto livre exigiria outro desenho experimental. [Código e denominadores](../evaluation/run.py)

Todos os 34 tempos individuais antigos da regra eram zero. Neste Python para Windows, o relógio monotônico usava GetTickCount64 com resolução declarada de 15,625 ms. A unidade de tempo era maior que a operação e o resumo ainda arredondava a duas casas. Agora cada caso usa o mesmo snapshot e instante lógico para mil repetições de reconciliação e exportação. O tempo do lote em nanossegundos, a contagem e a média ficam no resultado bruto. O contador usa QueryPerformanceCounter, com resolução declarada de 100 ns. Nesta execução a média foi **0,003556 ms por classificação**. O caminho MCP também inicia subprocesso e faz I/O. Os tempos cobrem trabalhos distintos. [Resultados brutos](../results/evaluation.json)

## Execução observada

- O Pytest aprovou 38 testes de domínio, recuperação, adversariais, agente, avaliação e integração. Houve um aviso de depreciação da Starlette no cliente de testes.
- O TypeScript e o build Vite concluíram. O npm verificou 47 pacotes e informou zero vulnerabilidades conhecidas. O pip check confirmou compatibilidade e o pip-audit consultou os requisitos fixados sem apontar vulnerabilidades conhecidas.
- O navegador Chrome executou o caso pago até a reconsulta final, o bloqueio do caso sem pagamento e o caso de informação insuficiente. Em outro processo, um endpoint de teste indisponível em loopback acionou o fallback. O Chrome verificou o modo efetivo e a explicação visível. Doze capturas documentam a interface. [Índice de imagens](screenshots/README.md)
- O motor acertou 34/34 classificações. A integração registrou 121/122 leituras bem-sucedidas e uma falha de domínio esperada. A sonda negociou a sessão, descobriu oito contratos, rejeitou uma chamada inválida e uma ferramenta desconhecida e confirmou a persistência da evidência. Na requisição 3, PED-0001 retornou a categoria recebido_sem_processamento com a evidência `EVD-04ebae9b534e47be9e8e74dc62d7c9ab`. Na requisição 6, o destino indisponível gerou `EVD-03c0d411606441ccab64a48380ac1b12`. O encerramento teve código zero. [Mensagens JSON-RPC](../results/mcp-trace.json)
- As 22 investigações foram rastreáveis e os 22 dry runs preservaram o estado operacional. As 13 recuperações previstas foram verificadas. Os nove controles tiveram o bloqueio esperado, sete no plano e dois na execução. Houve zero efeitos sem autorização em 22 tentativas e zero efeitos duplicados em 13 repetições. Esses controles reutilizam pedidos e não devem ser somados como casos independentes. [Resumo](../results/evaluation-summary.json)
- No conjunto reservado, o roteiro offline cobriu 8/8 perguntas e identificou insuficiência em 2/2. Houve 38 chamadas MCP e zero chamadas ao provedor. Os modelos estático e agentivo permanecem sem medição real. O teste HTTP com resposta simulada comprova o contrato do adaptador. [Respostas individuais](../results/investigation-holdout.json)

## Avaliação posterior com provedor autorizado

No backend, após obter autorização para o orçamento, configure no arquivo local `.env` as variáveis abaixo. A demonstração offline pode continuar com `ENTREFIO_OFFLINE=1`. O avaliador tem ativação própria pelo argumento `--with-llm`.

| Configuração | Valor esperado |
|---|---|
| LLM_BASE_URL | URL base de um serviço compatível com Chat Completions. Padrão https://api.openai.com/v1. O adaptador acrescenta /chat/completions. Use HTTPS para serviço remoto. |
| LLM_API_KEY | Credencial local do provedor, enviada no cabeçalho Authorization com o esquema Bearer. |
| LLM_MODEL | Identificador habilitado na conta e compatível com messages, max_completion_tokens=400 e response_format do tipo json_object. Nenhum modelo comercial foi homologado nesta fase. |
| LLM_INPUT_USD_PER_MILLION e LLM_OUTPUT_USD_PER_MILLION | Preços decimais contratados, por milhão de tokens. Permitem estimar custo das respostas com usage. O limite monetário deve ser definido na conta do provedor. |

O conteúdo JSON textual retornado em choices[0].message.content é validado pelo esquema Pydantic. Timeout HTTP de 7 s, limite estático de 10 s e, no agente, padrões de 5 decisões, 5 chamadas MCP, 5 s por turno e 14 s no ciclo. Erro HTTP, timeout ou citação inválida encerram a tentativa correspondente ou acionam o roteiro offline. A avaliação trata fallback como falha do modo agentivo. [Adaptador](../backend/agent.py) · [Limites configuráveis](agent-validation.md)

Em PowerShell, com ambiente instalado, execute o bloco abaixo **somente se as três repetições e seu custo estiverem autorizados**. Nos limites padrão, oito perguntas com uma requisição estática e até cinco decisões agentivas cada admitem até 48 requisições por execução. A latência estática começa com o catálogo já montado. Os resultados individuais incluem erros. O total de tokens depende da cobertura de usage pelo provedor.

```powershell
1..3 | ForEach-Object {
  & .\.venv\Scripts\python.exe -m evaluation.run --with-llm --output "results/authorized/run$_/evaluation.json"
  if ($LASTEXITCODE -ne 0) { throw "Falha na repetição $_" }
}
```

Mantenha o mesmo modelo, limites e perguntas nas três execuções. Agrupe investigation-holdout.json por ID da pergunta e abordagem. Para cada métrica numérica calcule média e desvio-padrão amostral das repetições, preservando o número de observações e falhas. Examine as ferramentas selecionadas em ordem e confronte cada afirmação com a evidência necessária. Um acerto final sozinho não demonstra uma boa consulta de seguimento. Só cabe declarar benefício agentivo nos casos em que essa comparação o sustentar.

## Reprodução e entrega

Na raiz extraída, siga o [README](../README.md) para instalar Python, Node, dependências e configurar a chave do operador local. A instalação inicial requer acesso aos registros de pacotes. Para uma verificação automatizada do ZIP a partir do checkout, com Chrome disponível, use Playwright Core resolvível pelo Node (neste ambiente em .tools/node_modules). Para outro Chrome, configure ENTREFIO_CHROME com o executável.

```powershell
.\.venv\Scripts\python.exe scripts/verify.py --browser
.\.venv\Scripts\python.exe scripts/verify.py --archive release/entrefio-v1.0.0-rc1.zip --browser
Get-FileHash release/entrefio-v1.0.0-rc1.zip -Algorithm SHA256
```

O manifesto, o checksum e o registro da instalação isolada acompanham o ZIP na pasta release do checkout. O manifesto descreve o conteúdo empacotado. A confirmação da instalação fica externa para identificar o arquivo exato validado. A documentação de instalação também está dentro do pacote.

Para a banca, use o [roteiro executivo](presentation-material.md), o [guia de entrevista](interview-guide.md) e as [capturas](screenshots/README.md). Restam o cotejo com o enunciado oficial, a avaliação de LLM se autorizada e a decisão do candidato sobre a submissão. O prazo informado pelo candidato é 29/11/2026 às 23h59. O escopo verificado é o sandbox local.
