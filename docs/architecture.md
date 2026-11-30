# Arquitetura

```mermaid
flowchart LR
    UI["Console React"] --> API["FastAPI"]
    API --> Host["Host de investigação"]
    Host --> LLM["LLM opcional"]
    Host --> Client["Cliente MCP oficial"]
    API --> Client
    Client -->|"JSON-RPC via stdio"| Server["Servidor FastMCP"]
    Server --> Rules["Reconciliação e recuperação"]
    API --> Approval["Aprovação do operador"]
    Rules --> Data[("SQLite")]
    Approval --> Data
```

Os simuladores persistem pedido, pagamento, evento, tentativa HTTP e destino como registros distintos. O pedido carrega um identificador de correlação. As demais entidades se relacionam por pedido, evento ou incidente. O motor de regras avalia o estado agregado com uma tolerância configurável. A central detecta novas divergências na atualização do painel.

O host descobre ferramentas a cada sessão. A investigação aceita uma pergunta, recupera evidências e grava fatos, hipóteses, lacunas e impacto. Quando configurado, o provedor escolhe consultas a cada turno e pode concluir com referências a observações canônicas. O diagnóstico primário vem da reconciliação determinística. Uma restauração muda a geração do banco e invalida as sessões anteriores. A publicação do relatório também confere a impressão do pedido.

O dry run grava apenas o plano, a evidência e a auditoria. A prova de aprovação é vinculada a esse plano e às condições observadas. A execução corretiva grava uma tentativa no transporte, atualiza o destino e deixa o incidente aguardando verificação. Outra chamada lê origem e destino antes de encerrar o incidente.
