# Identidade e componentes da RC2

O console acompanha um pedido da origem até o acesso. O símbolo original mostra dois percursos que se cruzam, com uma interrupção na passagem inferior para preservar a leitura em tamanho pequeno. O wordmark acompanha a navegação. O favicon usa apenas os percursos. [Marca em fundo claro](../frontend/public/wordmark-light.svg) · [Marca em fundo escuro](../frontend/public/wordmark-dark.svg)

| Uso | Escolha |
|---|---|
| Navegação e marca | Fundo #101D26, traço #52DFB3 e texto branco. |
| Superfícies e texto | Canvas #F5F7FA, superfície branca, primeiro plano #17232D, secundário #536371 e divisórias #DEE5EA. |
| Ação e estado | Ação principal #08745F, sucesso #087F68, atenção #B45309, perigo #B91C1C. Os estados têm rótulos textuais. |
| Tipografia | Geist Variable na interface e Geist Mono Variable para IDs, horários técnicos e registros. Fontsource fornece os arquivos no build local, com licença OFL nos pacotes. Fallbacks system-ui e monospace. |
| Escala | Títulos de página 24–28 px, de seção 17 px, texto 13–14 px, metadados 11–12 px. A navegação usa 232 px no desktop. |
| Interação | Botões e links têm foco visível. Transições de cor de 150 ms respeitam a preferência por movimento reduzido. |
| Evidência | Verde nos vínculos navegáveis, âmbar para hipótese e texto explícito para informação ausente. O modo efetivo é neutro. |

O painel inicial usa uma faixa contínua de indicadores, uma jornada de cinco etapas e a tabela de incidentes. A leitura de cada dimensão vem do snapshot do pedido identificado no cabeçalho da jornada. A recuperação ocupa uma área própria, com impressão do plano, estado previsto, autorização e reconsulta. [Estilos](../frontend/src/style.css) · [Jornada](../frontend/src/journey.tsx) · [Workspace](../frontend/src/workspace.tsx)
