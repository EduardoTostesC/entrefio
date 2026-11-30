# Revisão de produto • RC2

| Problema observado na RC1 | Alteração e forma de conferir |
|---|---|
| Apenas quatro destinos globais. A recuperação era acessível dentro do incidente. | A navegação oferece filas de investigação e recuperação. Selecionar um incidente na segunda abre diretamente o plano. |
| O dashboard exigia abrir o relatório para distinguir o HTTP recebido do efeito no destino. | A jornada do pedido em foco alinha origem, pagamento, transporte, processamento e acesso. No caso inicial, aparecem HTTP 200, processamento falho e acesso ausente. |
| Os cartões tinham o mesmo peso visual e o histórico de resoluções estava no rodapé. | Uma faixa de cinco indicadores inclui resoluções confirmadas e volume bruto dos pedidos em revisão. A tabela continua sendo a principal lista de trabalho. |
| Configuração de LLM e resultado efetivo podiam parecer equivalentes. | A shell identifica a configuração. O relatório exibe o modo efetivo e o motivo de fallback quando o host o registra. |
| A lista de chamadas exigia abrir a evidência para identificar o escopo. | Cada leitura nova aceita mostra os argumentos de pedido/incidente disponíveis, duração e referência. Registros antigos continuam legíveis. |
| Mensagem de conclusão da execução era genérica. | Após o reprocessamento a mensagem pede verificação. A situação do incidente vem do backend. |

## Inspeção em Chrome

O navegador carregou a aplicação compilada com banco temporário. O roteiro percorreu visão operacional, central, filas, investigação, evidência expandida, dry run, aprovação, reconsulta, auditoria, laboratório e insuficiência. As capturas de cada estado foram feitas a 1440 × 900, 1280 × 720 e 390 × 844. O teste compara a largura do documento à viewport em cada captura. No celular, tabelas largas têm rolagem própria. O mesmo roteiro exercitou erro HTTP de carga e recarga, busca vazia, link de salto, abertura por teclado e foco na evidência selecionada. O cenário de indisponibilidade usa um servidor separado e confirma a indicação de fallback. [Roteiro executável](../scripts/browser-check.cjs)

Contrastes calculados por luminância relativa sRGB para texto normal: principal sobre branco 15,97:1, secundário sobre branco 6,19:1, branco no botão principal 5,72:1, item ativo de navegação 8,98:1, severidade alta 7,64:1 e estado aberto 6,80:1. Esses pares superam 4,5:1. A inspeção cobre os fluxos ensaiados, sem auditoria formal com leitor de tela.

| Tela | Antes | Depois |
|---|---|---|
| Visão operacional | [RC1](screenshots/rc1/desktop-visao-operacional.png) | [RC2](screenshots/desktop-visao-operacional.png) |
| Investigação | [RC1](screenshots/rc1/desktop-investigacao.png) | [RC2](screenshots/desktop-investigacao.png) |
| Aprovação | [RC1](screenshots/rc1/desktop-aprovacao.png) | [RC2](screenshots/desktop-aprovacao.png) |
| Celular | [RC1](screenshots/rc1/mobile-visao-operacional.png) | [RC2](screenshots/mobile-visao-operacional.png) |

As imagens adicionais por viewport ficam em `docs/screenshots/responsive/`. A captura canônica de cada estado fica diretamente em `docs/screenshots/`.
