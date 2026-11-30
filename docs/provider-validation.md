# Validação de provedor • RC4

O ping autenticado retornou HTTP 200 e JSON válido com o modelo **baidu/ernie-5.5-flash-preview:free**. O verificador consultou o catálogo, exigiu preço zero para todos os campos anunciados e confirmou a rota antes da inferência. A credencial autorizada foi injetada exclusivamente no processo. A origem da falha histórica era a ausência de LLM_API_KEY no .env deste checkout. CLI, API, verificador e avaliador usam o arquivo da raiz e respeitam variáveis já definidas no processo. O .env.example é um modelo de instalação.

| Ensaio remoto | Respostas observadas | Desfecho |
|---|---|---|
| Ping | 1 chamada, 77 tokens de entrada e 39 de saída, 1.640 ms no procedimento | JSON validado por Pydantic, HTTP 200. |
| Investigação inicial | 2 chamadas, 1.716 tokens de entrada e 615 de saída, 7.017 ms | O modelo escolheu o destino. A segunda resposta usou os 400 tokens disponíveis e falhou na validação. O host retomou o roteiro offline. |
| Investigação após ajuste | 4 chamadas, 3.609 tokens de entrada e 1.887 de saída, 14.353 ms | Três seleções de ferramenta e uma conclusão aceita com quatro fatos citados. Modo agentivo, sem fallback. |

O teto de saída das decisões passou de 400 a 1.200 tokens. O ping mantém 400. A requisição usou Chat Completions, Bearer, max_completion_tokens e response_format=json_object. O host validou choices[0].message.content. A última resposta consumiu 1.147 tokens de saída. A rejeição inicial coincidiu com o teto; seu registro antigo não inclui finish_reason. Na execução posterior, os quatro turnos retornaram stop. O prompt passou a pedir fatos primários para cada parte da pergunta. As perguntas reservadas permaneceram congeladas. [Primeiro ensaio](../results/rc4-live.json) · [Investigação concluída](../results/rc4-agent.json)

A RC4 consumiu **8 requisições remotas**, uma de catálogo e sete de inferência. Somadas à consulta pública anterior, são **9/10 no contador local**, com **uma restante**. As sete respostas informaram 5.402 tokens de entrada e 2.541 de saída. Preços de entrada e saída anunciados: zero. A cota efetiva da conta permanece desconhecida. Nenhuma rodada A/B/C com modelo remoto foi executada. A estimativa segue de 16 a 48 requisições de inferência por rodada. Um pedido gratuito bem-sucedido não demonstra superioridade em uma população de incidentes.

O modelo Ling gratuito e o roteador automático permanecem alternativas de diagnóstico sem ensaio de inferência nesta versão. O roteador não participa de comparação que dependa de um ID fixo. [Ling](https://openrouter.ai/inclusionai/ling-3.2-flash:free) · [Modelos gratuitos](https://openrouter.ai/collections/free-models) · [Limites](https://openrouter.ai/docs/api/reference/limits)

## Ensaio local independente

Ollama já estava instalado, com gemma3:4b, qwen3:8b e qwen3.5:27b disponíveis no disco. O computador tinha Ryzen 7 5700X, cerca de 32 GiB de RAM, RTX 4060 com 8.188 MiB de VRAM e cerca de 545 GiB livres. A observação local mostrou o Gemma de 4B carregado inteiramente na GPU. O Qwen de 8B ocupa cerca de 5,2 GB em disco e é candidato a teste, dependendo da janela de contexto. O de 27B ocupa cerca de 17 GB e excede a VRAM disponível. Nenhum modelo foi baixado.

O serviço foi iniciado em 127.0.0.1 com nuvem desabilitada. Houve timeouts nas primeiras tentativas. Depois do carregamento, Gemma retornou HTTP 200; na tentativa em modo JSON simples a decisão foi inválida. O adaptador local passou a enviar o esquema Pydantic por json_schema e max_tokens, com até 45 s por turno e 90 s por ciclo. No ensaio com esquema, o modelo fez quatro leituras, incluindo a de acesso, e sua quinta decisão foi rejeitada pelo host. O resultado efetivo foi offline. O teste local demonstra inferência e invocação de ferramentas; a conclusão aceita sem fallback foi obtida somente no ensaio remoto. [Timeout inicial](../results/rc4-local.json) · [Timeout com serviço iniciado](../results/rc4-local-warm.json) · [Ensaio após carga](../results/rc4-local-preloaded.json) · [Decisão inválida](../results/rc4-local-final.json) · [Ensaio com esquema](../results/rc4-local-schema.json) · [API local](https://docs.ollama.com/api/openai-compatibility)
