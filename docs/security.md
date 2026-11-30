# Segurança do sandbox

- A inicialização padrão usa loopback. As rotas de comando exigem a chave do operador em cabeçalho. O console guarda a chave em memória e a configuração local fica fora do Git.
- O host de investigação recebe uma lista permitida de ferramentas de leitura. A seleção pelo modelo é validada por enumeração. Logs externos ficam restritos à visualização de evidência e o modelo recebe fatos derivados. Respostas com referências inexistentes são descartadas.
- O plano contém uma impressão SHA-256 do pedido, pagamento, eventos, tentativas e destino. O backend compara a impressão e reavalia as regras dentro de uma transação de escrita.
- O identificador imprevisível da aprovação pertence a um único plano, expira em dez minutos e fica fora dos relatórios e da auditoria pública. A interface exige confirmação explícita do operador. Uma aprovação nova substitui autorizações anteriores do incidente. A validade também é verificada ao repetir uma execução.
- Uma restrição única por pedido, plano e aprovação impede efeitos repetidos. Uma repetição do mesmo plano retorna a execução existente. Uma falha antes do commit reverte a tentativa e o acesso. A verificação reconsulta a operação e registra o fechamento após confirmação.
- O cliente valida argumentos contra o esquema descoberto e contra o escopo da investigação. O backend limita uma investigação em andamento e até três investigações com provedor por minuto. Os limites agentivos de turnos, chamadas e tempo são configuráveis. [Validação do agente](agent-validation.md)
- A restauração invalida as sessões de investigação anteriores. Antes de gravar o relatório, o backend revalida a geração do sandbox, a impressão da operação e as evidências.

O modelo de confiança corresponde a um operador local. A chave compartilhada, o acesso ao arquivo SQLite e a possibilidade de restaurar toda a demonstração inviabilizam seu uso como trilha de auditoria de produção.
