# Limitações

- O enunciado detalhado do processo seletivo permanece pendente. O escopo atual é um protótipo independente.
- O ERNIE concluiu um caso com MCP real; o primeiro ensaio com o mesmo pedido terminou em fallback. A comparação A/B/C continua pendente. O Gemma local invocou ferramentas, mas não produziu conclusão aceita no ensaio. [Resultados por tentativa](provider-validation.md)
- Os estados são sintéticos e compartilham um SQLite local. A correção testa as garantias transacionais locais. Uma integração distribuída exigiria validar idempotência, autenticação e confirmação do destino real.
- O modelo de aprovação tem um operador local. O sandbox usa restauração destrutiva dos dados de teste, sem retenção externa da auditoria.
- A verificação é iniciada pelo operador. A detecção automática de novas violações da janela ocorre na atualização do painel. Não há coletor assíncrono.
- O laboratório permite uma única execução corretiva por pedido, suficiente para o fluxo de uma jornada sintética.
