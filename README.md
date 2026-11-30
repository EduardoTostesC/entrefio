# Entrefio

O material da RC4 reúne uma CLI independente do site, três casos offline, uma investigação concluída com modelo real e o roteiro de apresentação. [Executar no terminal](submission/README.md) · [Afirmações e evidências](submission/claims-and-evidence.md) · [Roteiro do vídeo](submission/video-3min.md)

**Cada evento conectado. Cada operação verificada.**

Entrefio é um agente de reconciliação e recuperação de integrações digitais via Model Context Protocol. O caso principal começa com um pagamento aprovado e um webhook recebido com HTTP 200. A divergência aparece no destino, onde o acesso ao produto ainda está ausente.

Proposta independente de Adilson Eduardo Tostes Carmo, estudante de Sistemas de Informação na UENP, para o Programa de Estágio YouShop 2027. O protótipo usa dados e sistemas sintéticos. O enunciado oficial segue pendente de revisão.

## Executar localmente

Pré-requisitos: Python 3.12 e Node.js 22.12+ com npm. As instalações iniciais baixam dependências. A demonstração determinística funciona offline após a instalação.

No Windows, a partir da raiz:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

Abra [o console local](http://127.0.0.1:8000). No menu **Chave do operador**, informe o valor de `ENTREFIO_OPERATOR_KEY` gerado em `.env`. A chave autoriza ações no sandbox local e fica em memória durante a sessão do console.

No macOS ou Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/configure.py
(cd frontend && npm ci && npm run build)
.venv/bin/python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

## Demonstração

1. Abra o incidente **INC-0001** no painel. Execute a investigação e abra uma evidência para comparar o HTTP 200 ao estado de acesso.
2. Na aba **Recuperação**, execute o dry run. Confirme a autorização e execute o reprocessamento.
3. Clique em **Verificar resultado**. O incidente passa de **A verificar** a **Resolvido** após a nova leitura de origem e destino.
4. Abra **INC-0002** e simule. A tentativa de acesso sem pagamento é bloqueada.
5. Injete **Dados incompletos** no **Laboratório** e investigue. O relatório explica por que o acesso permanece sem confirmação.
6. Veja os registros em **Auditoria** e use a restauração no **Laboratório** para repetir a demonstração.

## Testes e avaliação

```powershell
.\.venv\Scripts\python.exe scripts/verify.py
.\.venv\Scripts\python.exe scripts/verify.py --isolated
```

O primeiro comando instala o frontend a partir do lockfile, compila, roda o Pytest e gera avaliações e rastro MCP. O segundo extrai um pacote limpo, instala um ambiente novo e executa o procedimento sem alterar o banco local. O experimento usa bases SQLite temporárias. Nos sistemas POSIX, substitua o executável por `.venv/bin/python`.

Para gerar o ZIP de código-fonte e evidências, execute `python scripts/package_source.py` no ambiente virtual. Por padrão ele fica em `.tools/entrefio-source.zip`. A lista permitida exclui o banco, `.env`, dependências instaladas e arquivos do Git. Consulte o [resumo experimental](results/evaluation-summary.json) e o [registro de evidências](docs/submission-evidence.md).

## RC2 • interface e OpenRouter

O console identifica a configuração do provedor na navegação e o modo efetivo em cada investigação. A RC2 restringe o modelo remoto às rotas gratuitas autorizadas do OpenRouter. Configure a chave apenas no backend. Para reproduzir a demonstração sem tráfego, use ENTREFIO_OFFLINE=1. [Configuração e orçamento](docs/provider-configuration.md) · [Validação observada](docs/provider-validation.md)

[Relatório da RC2](docs/rc2-report.md) · [Antes e depois](docs/ux-review.md) · [Design system](docs/design-system.md)

## Referências do projeto

- [Relatório da candidata v1.0.0-rc1](docs/final-report.md) · [Apresentação de três minutos](docs/presentation-material.md) · [Guia de entrevista técnica](docs/interview-guide.md)

- [Arquitetura](docs/architecture.md) · [Integração MCP](docs/mcp-integration.md) · [Segurança](docs/security.md)
- [Metodologia](docs/methodology.md) · [Roteiro de demonstração](docs/demo-script.md) · [Resultados e progresso](docs/progress.md)
- [Escopo preliminar](docs/challenge-compliance.md) · [Limitações](docs/limitations.md) · [Uso de IA](docs/ai-usage.md)
- [Auditoria técnica](docs/technical-audit.md) · [Diferenciação](docs/competitive-differentiation.md) · [Capturas](docs/screenshots/README.md)

A execução remota e a tentativa local têm resultados distintos. [Relatório atual do provedor](docs/provider-validation.md) · [Apresentação executiva](submission/apresentacao.md) · [Captura do modo agentivo](submission/screenshots/agentivo-real.png)
