# Decisões técnicas

| Decisão | Motivo |
|---|---|
| MCP por stdio e subprocesso local | Exercita o protocolo real e mantém o servidor de ferramentas sem porta HTTP |
| FastAPI servindo o build React | Uma URL local para o console e a API |
| SQLite com chaves estrangeiras e BEGIN IMMEDIATE | Persistência reproduzível e controle da concorrência de escrita |
| Fotografia versionada por hash SHA-256 | Um plano perde validade quando a operação muda |
| Diagnóstico determinístico e investigação agentiva opcional | Demonstração reproduzível com o provedor escolhendo leituras e referências verificadas |
| Centavos inteiros | Agregação financeira exata |
| Provedor substituível | O host valida decisões estruturadas e mantém o transporte MCP desacoplado |
