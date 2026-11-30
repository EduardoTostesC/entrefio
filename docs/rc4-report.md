# RC4 • relatório de entrega

O checkout da RC3 não tinha commit. O estado Git e o snapshot prévio do código foram preservados em .tools/rc4-baseline-20261127163117. A regressão inicial confirmou 42 testes aprovados. A credencial fornecida para a sessão resolveu o impedimento de autenticação. Ela foi utilizada em memória, sem cópia para arquivos do projeto. A classificação, o conjunto reservado, os oito contratos MCP e o fluxo de recuperação mantiveram suas responsabilidades.

| Alteração | Arquivos e comprovação |
|---|---|
| Decisões orientadas ao objetivo, teto maior para saída estruturada, modelo e duração por tentativa | backend/agent.py, evaluation/run.py. O JSON simples funcionou no OpenRouter. O adaptador Ollama restringe o endpoint ao loopback, omite o cabeçalho de autenticação e solicita o esquema Pydantic. |
| Execução independente e leitura humana no terminal | backend/cli.py oferece --summary e --local-model, reutilizando investigate_order e o SDK MCP. A investigação remota foi iniciada pela CLI, sem requisição à API da interface. |
| Integridade e atualidade | backend/investigation.py confronta o payload da chamada com a evidência persistida, registra etapas e fatos observados. backend/api.py compara geração e impressão digital do pedido para identificar relatório desatualizado. Uma modificação do payload com o ID preservado é rejeitada. |
| Workspace do agente | frontend/src/workspace.tsx e types.ts mostram a pergunta que gerou o relatório, modelo, horário, escopo, observações e exportação JSON. O histórico continua acessível quando o pedido muda. A atualização de main.tsx identifica a RC4. [Tela real](../submission/screenshots/agentivo-real.png) |
| Regressão | tests/test_mcp.py cobre adulteração da evidência. tests/test_agent.py exercita JSON local inválido e tentativa de aprovar por mensagem. scripts/browser-check.cjs verifica exportação e estado histórico após recuperação. |
| Material | submission reúne resumo executivo, arquitetura, afirmações e evidências, gravação sugerida, capturas e conteúdo de nove slides. O guia de entrevista relaciona as decisões às funções do código. |

O OpenRouter completou um caso real com quatro fatos verificáveis. A primeira tentativa remota e as tentativas de conclusão com Gemma local acionaram o fallback. O [relatório do provedor](provider-validation.md) registra números, modelo, cotas e limitações de cada ensaio. A execução controlada do benchmark com modelos estático e agentivo não cabe na tentativa restante e exige nova autorização. Os resultados de 34 casos de regras não constituem medida de inteligência do modelo.

A RC4 inclui apenas os materiais selecionados pelo empacotador, código, documentação e evidências sintéticas. As releases anteriores ficam preservadas no checkout. O checksum e a verificação da instalação limpa acompanham o ZIP externamente. Nenhum serviço foi publicado. Dependem do candidato a revisão do enunciado oficial, a gravação do vídeo, a decisão sobre novas cotas e o envio final. Para futuras sessões autenticadas, configure uma credencial no .env da raiz ou no ambiente do processo. A chave do anexo não foi persistida.
