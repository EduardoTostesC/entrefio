# Capturas da demonstração

As capturas da versão anterior ficam em `rc1/`. As variantes adicionais por resolução ficam em `responsive/`. [Comparação visual](../ux-review.md)

As imagens foram produzidas em Chrome real por Playwright. A aplicação serviu o build do frontend e uma base SQLite temporária, em modo determinístico offline.

| Tela | Captura |
|---|---|
| Visão operacional | [Desktop](desktop-visao-operacional.png) · [Mobile](mobile-visao-operacional.png) |
| Central de incidentes | [Desktop](desktop-central-incidentes.png) |
| Caso A, diagnóstico e linha do tempo | [Desktop](desktop-investigacao.png) |
| Caso A, evidência aberta | [Desktop](desktop-evidencia.png) |
| Caso A, estado atual e previsto antes da execução | [Desktop](desktop-dry-run.png) |
| Caso A, autorização registrada | [Desktop](desktop-aprovacao.png) |
| Caso A, resultado da nova leitura | [Desktop](desktop-recuperacao-verificada.png) |
| Caso B, bloqueio de recuperação sem pagamento | [Desktop](desktop-plano-bloqueado.png) |
| Caso C, informação insuficiente | [Mobile](mobile-informacao-insuficiente.png) |
| Laboratório | [Desktop](desktop-laboratorio.png) |
| Registro de recuperação | [Desktop](desktop-auditoria.png) |

As áreas visíveis usadas para testar a responsividade foram 1440 × 900, 1280 × 720 e 390 × 844 na RC2. As imagens mostram a página inteira. O teste também percorre o bloqueio do Caso B, recuperação de falha de carga, busca sem resultados, foco por teclado em uma evidência e restauração. [Script](../../scripts/browser-check.cjs)

As combinações de texto verificadas tiveram contraste mínimo de 5,72:1 no botão primário. Também foram conferidas as cores de texto principal e secundário, navegação ativa, marcador de erro e indicador de modo. [Estilos](../../frontend/src/style.css)
