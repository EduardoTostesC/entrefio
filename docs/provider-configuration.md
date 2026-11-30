# OpenRouter no Entrefio

O provedor escolhido para inferência remota é OpenRouter. O backend utiliza httpx, autenticação Bearer e POST em /chat/completions. O cliente solicita JSON, limita a saída a 400 tokens no ping e 1.200 por decisão com max_completion_tokens e valida choices[0].message.content localmente com Pydantic. Os campos de usage alimentam a contagem quando informados. [Adaptador](../backend/agent.py) · [Documentação do serviço](https://openrouter.ai/docs)

Após instalar pelo README, configure no arquivo local .env:

```dotenv
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=baidu/ernie-5.5-flash-preview:free
LLM_API_KEY=
ENTREFIO_OFFLINE=0
ENTREFIO_AGENT_SECONDS=30
ENTREFIO_AGENT_TURN_SECONDS=15
```

Preencha LLM_API_KEY somente nesse arquivo. A chave do operador do console é outra credencial. Reinicie o backend para aplicar alterações. O modo offline pode ser forçado com ENTREFIO_OFFLINE=1.

O adaptador aceita o modelo principal, inclusionai/ling-3.2-flash:free e openrouter/free. O último serve para diagnóstico e a avaliação comparativa exige modelo fixo. O roteamento exige suporte aos parâmetros, limita a zero os preços de entrada, saída e requisição e desabilita fallback entre provedores. Nenhum pool de modelos é enviado. A lista de modelos e o teto de preço se aplicam também ao backend normal. [Seleção de provedores](https://openrouter.ai/docs/guides/routing/provider-selection)

O teste ao vivo verifica primeiro o catálogo. O contador transacional local em data/openrouter-budget.sqlite é compartilhado pelo console, teste de conectividade e avaliador neste checkout. A reserva ocorre antes do envio e persiste em falhas e reinícios. O limite inicial é de dez tentativas. HTTP 429 encerra a tentativa, registra Retry-After e impede novo envio durante o intervalo. O processo não repete automaticamente uma chamada. O timeout HTTP é de 15 s. O limite de cinco decisões por investigação continua vigente.

```powershell
.\.venv\Scripts\python.exe -m evaluation.provider_check
.\.venv\Scripts\python.exe -m evaluation.provider_check --live
```

O primeiro comando verifica configuração sem tráfego. O segundo requer autorização para uso da cota. Faz uma consulta de catálogo, um ping JSON e, somente após resposta válida com modelo fixo, uma investigação no INC-0001 de uma base temporária. O registro contém o modelo devolvido, status HTTP, duração, contadores disponíveis, decisões públicas, referências e modo efetivo. O teste com openrouter/free termina após o ping. [Procedimento](../evaluation/provider_check.py)

Uma rodada completa do conjunto reservado pede oito respostas estáticas e até quarenta decisões agentivas. Planeje **até 48 requisições de inferência por rodada**, com o mesmo ID de modelo. O mínimo teórico é 16 se cada resposta agentiva encerrar no primeiro turno. O orçamento inicial de dez é insuficiente para a rodada. A cota real disponível depende do uso na conta. Uma autorização futura para o experimento exige dimensionar o limite do checkout e a cadência de requisições conforme essa cota antes de usar --with-llm. [Limites do serviço](https://openrouter.ai/docs/api/reference/limits)

## Alternativa local na CLI

Com Ollama em 127.0.0.1:11434 e o modelo já instalado, execute `python -m backend.cli investigate PED-0001 "O acesso foi concedido?" --local-model gemma3:4b --summary`. Também é possível selecionar qwen3:8b. O adaptador usa o mesmo ciclo, permite somente os dois nomes locais e omite autenticação remota. Para exportar, coloque --output resultado.json antes de investigate. Nenhum comando de instalação de modelo integra esse fluxo. O teste real com Gemma e suas limitações estão no [registro observado](provider-validation.md).

Para uso futuro remoto, configure a credencial diretamente em `.env` na raiz ou na variável LLM_API_KEY do processo. A credencial fornecida para a RC4 não foi gravada. Uma tentativa remota restante não é orçamento suficiente para repetir a demonstração completa. A gravação já validada está disponível em results/rc4-agent.json.
