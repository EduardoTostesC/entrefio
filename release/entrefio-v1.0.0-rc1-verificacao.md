# Verificação da distribuição local

O ZIP entrefio-v1.0.0-rc1.zip, SHA-256 `795b8cd778c2b19de7f00515369952db4f112e3805f4070ab67e12b706304d1a`, foi extraído em um diretório temporário. A verificação criou um ambiente Python novo, instalou os requisitos, configurou o sandbox e iniciou a aplicação a partir dos arquivos extraídos. O arquivo distribuído manteve o mesmo checksum após o ensaio.

| Etapa | Resultado observado |
|---|---|
| Integridade | 83 arquivos com hashes conferidos, incluindo 12 PNGs. Teste de integridade ZIP concluído. |
| Instalação | Windows, Python 3.12.10, SDK MCP 1.30.0. pip check passou. A API respondeu ao primeiro acesso com sete pedidos sintéticos. |
| Frontend | npm ci, TypeScript e Vite concluídos. |
| Suíte | 38 testes aprovados em 34,20 s. Um aviso de depreciação da Starlette no cliente de testes. |
| Avaliação independente da instalação | 34 casos e oito perguntas. Todas as contagens, proporções e desfechos do resumo coincidiram com os empacotados. Horários e médias de latência foram excluídos dessa comparação. |
| Chrome real | Recuperação do pedido pago até a reconsulta, bloqueio sem pagamento, informação insuficiente, navegação por teclado, largura móvel e restauração concluídos. |
| Indisponibilidade de provedor | Segundo processo local com endpoint de teste inacessível. O navegador confirmou aviso de retomada determinística e modo efetivo offline no diagnóstico. |
| Resultado do verificador | Código de saída 0. |

Comando executado na raiz do checkout com Chrome e Playwright Core 1.58.2 disponíveis:

```powershell
.\.venv\Scripts\python.exe scripts/verify.py --archive release/entrefio-v1.0.0-rc1.zip --browser
```

[Manifesto por arquivo](entrefio-v1.0.0-rc1.manifest.sha256) · [Checksum do ZIP](entrefio-v1.0.0-rc1.zip.sha256)
