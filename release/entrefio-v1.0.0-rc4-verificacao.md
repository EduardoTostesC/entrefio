# Verificação independente da RC4 • 27/11/2026

O ZIP contém 165 arquivos, com 8.448.106 bytes e SHA-256 **d9a8760cb450bf47133fdf1de8e788ba6ba59fc98be2b829dce10eac4bb9bb4b**. O teste de integridade ZIP passou e o manifesto registra o hash de cada membro. A inspeção conferiu links da pasta submission, exclusão de .env, bancos e ambientes instalados, ausência de valores de chave locais e de tokens reconhecíveis do OpenRouter. O arquivo reservado evaluation/holdout.json coincidiu byte a byte com o da RC3. Os hashes dos três pacotes anteriores foram preservados.

O comando `python scripts/verify.py --archive release/entrefio-v1.0.0-rc4.zip --browser` instalou o pacote em ambiente Python novo, inicializou o sandbox e verificou a resposta da API. pip check, npm ci, TypeScript e Vite concluíram. A suíte isolada aprovou 44 testes em 39,72 s, com zero falhas e um aviso de depreciação da Starlette no cliente de testes. A avaliação reproduziu as contagens e proporções do checkout, excluindo tempos de execução e timestamps. O ensaio Chrome concluiu o fluxo de recuperação, bloqueio, insuficiência, exportação do relatório, identificação de snapshot desatualizado e fallback quando o provedor estava indisponível. O verificador terminou com código zero.

O ensaio de inferência foi realizado no checkout com o contador compartilhado. A instalação isolada foi verificada offline e contém os registros brutos do ensaio real. A repetição do pacote não consumiu cota remota.

[ZIP](entrefio-v1.0.0-rc4.zip) · [Manifesto](entrefio-v1.0.0-rc4.manifest.sha256) · [Checksum](entrefio-v1.0.0-rc4.zip.sha256)
