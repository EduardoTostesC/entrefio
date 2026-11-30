# Verificação independente do pacote RC2

Em 27/11/2026, scripts/verify.py --archive release/entrefio-v1.0.0-rc2.zip --browser extraiu o ZIP em um diretório temporário, criou um ambiente Python novo, instalou os requisitos e configurou um banco sintético separado. O dashboard respondeu com sete pedidos. O npm instalou a partir do lockfile. TypeScript e Vite compilaram a interface e as fontes locais.

Foram aprovados 41 testes em 37,48 s. Houve um aviso de depreciação da Starlette. A avaliação em instalação limpa reproduziu todas as contagens e proporções do resultado empacotado nos 34 casos e nas oito perguntas. A comparação desconsiderou horários e médias de latência. O Chrome executou o fluxo de recuperação, o bloqueio, a insuficiência, a restauração e a falha controlada de provedor. O procedimento completo terminou com código zero.

O pacote contém 139 arquivos. Sua integridade ZIP foi verificada. O manifesto contém o SHA-256 de cada membro. SHA-256 do pacote: `eeef06bdc853251872f84924a27704cd6a60e8a72df52f07ad1760fb18458f71`. A RC1 manteve seu checksum original.

[Pacote RC2](entrefio-v1.0.0-rc2.zip) · [Manifesto](entrefio-v1.0.0-rc2.manifest.sha256) · [Checksum](entrefio-v1.0.0-rc2.zip.sha256)
