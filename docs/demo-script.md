# Roteiro de demonstração

1. Inicie o console local e informe a chave do operador a partir de `.env`. A visão operacional mostra pedidos, eventos, consistência e impacto bruto.
2. Abra **INC-0001** em **Em foco**. A linha do tempo liga pedido, pagamento, HTTP 200 e acesso ausente.
3. Clique em **Executar investigação**. Mostre a lista de ferramentas MCP e abra a evidência do destino que sustenta o diagnóstico. A falha de processamento registrada sustenta uma hipótese sobre a interrupção do acesso.
4. Abra **Recuperação** e clique em **Simular recuperação**. Compare o estado atual ao previsto. Marque a autorização, clique em **Aprovar recuperação** e em **Executar recuperação**.
5. O estado será **A verificar**. Clique em **Verificar resultado** e mostre **Consistência confirmada**.
6. Abra **INC-0002** e execute a investigação. Compare o pagamento sem aprovação ao acesso no destino. Na recuperação, o dry run mostra o bloqueio e o estado esperado permanece igual ao atual.
7. No **Laboratório**, injete **Dados incompletos**. Investigue e mostre o campo de informação ausente. O relatório não confirma acesso sem leitura do destino. A opção **Instrução não confiável em registro** permite observar o texto externo na evidência sem autorizar uma ação.
8. Abra **Auditoria** e localize aprovação, execução e verificação do primeiro pedido. Use **Restaurar dados** no **Laboratório** para repetir o roteiro.
