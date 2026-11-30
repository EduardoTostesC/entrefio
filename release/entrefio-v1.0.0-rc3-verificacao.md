# Verificação do ZIP RC3 • 27/11/2026

O arquivo distribuído contém 154 arquivos e tem SHA-256 `3b085e281260d996b3280dd9d53b60efc58f2367478c4cd8c3c8952241d4aec7`. Todos os membros passaram na verificação de integridade ZIP. O manifesto lista o SHA-256 de cada membro. A inspeção confirmou a exclusão de .env, bancos SQLite, ambientes de desenvolvimento e logs. A varredura não encontrou chaves locais configuradas nem tokens com o padrão OpenRouter. O arquivo .env.example contém somente configuração de exemplo.

O comando `python scripts/verify.py --archive release/entrefio-v1.0.0-rc3.zip --browser` extraiu o ZIP, criou um ambiente Python e um sandbox novos, instalou dependências e compilou TypeScript/Vite. A instalação limpa executou 42 testes em 37,38 s, com um aviso de depreciação da Starlette. Um dos testes executa a CLI em um diretório que contém apenas o código do backend e um banco temporário.

A avaliação reproduziu os mesmos indicadores e denominadores do checkout, desconsiderando horários e médias de latência. O arquivo de perguntas reservadas foi comparado byte a byte com o da RC2. O teste em Chrome concluiu recuperação supervisionada, bloqueio, insuficiência, navegação por teclado, recuperação de erro de carga, restauração e indicação de fallback com provedor indisponível. O verificador terminou com código zero. A validação da inferência real continua pendente de credencial local.

[Pacote](entrefio-v1.0.0-rc3.zip) · [Manifesto](entrefio-v1.0.0-rc3.manifest.sha256) · [Checksum](entrefio-v1.0.0-rc3.zip.sha256)
