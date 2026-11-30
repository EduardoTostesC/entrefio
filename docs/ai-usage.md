# Uso de IA

O prompt do candidato orientou a implementação. Codex foi usado para criar o código, os dados sintéticos, os testes, a interface e a documentação, executar verificações e corrigir problemas encontrados.

Na execução da aplicação, o modo padrão é determinístico. O modo agentivo opcional usa um provedor de linguagem para escolher a próxima leitura e selecionar fatos observados. O armazenamento, a classificação, os cálculos e as permissões são definidos no código e verificados em testes. A suíte de regressão usa mocks identificados. Os ensaios separados com ERNIE via OpenRouter e Gemma via Ollama produziram registros reais. O ERNIE concluiu uma investigação com citações. O ensaio Gemma terminou em fallback. [Execuções](provider-validation.md)

As evidências experimentais são saídas de execução. A revisão do candidato, a gravação de uma apresentação e a adequação ao enunciado oficial são atividades distintas da implementação por Codex.
