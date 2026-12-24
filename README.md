# AutomationTest1 — Testes Automatizados para o SEI (Playwright + pytest)

Projeto de automação e testes E2E **100% via interface web no navegador** (Playwright + pytest — **sem uso de API/WebServices do SEI**) para o **SEI (Sistema Eletrônico de Informações)**, estruturado com **Page Object Model (POM)** e um **servidor mock local** que reproduz os principais seletores e a arquitetura de iframes (`ifrArvore` / `ifrVisualizacao`) do SEI 4.x.

## Funções implementadas em `ProcessoPage`

Todas as funções abaixo operam exclusivamente clicando, preenchendo e lendo elementos da interface web:

| Função | Método em `ProcessoPage` | Como funciona na interface |
|---|---|---|
| Ler documento | `ler_documento(identificador)` | Seleciona o documento em `#ifrArvore` e extrai metadados e texto em `#ifrVisualizacao` |
| Baixar documento | `baixar_documento(identificador, destino)` | Clica em **Baixar Documento** e captura o arquivo pelo evento `expect_download()` do navegador |
| Processos ligados | `listar_processos_relacionados()` | Abre **Relacionamentos do Processo** e lê a tabela `#tblProcessosRelacionados` |
| Atributos do processo | `obter_atributos_processo()` | Abre **Consultar/Alterar Processo** e lê NUP, tipo, data de autuação, especificação, interessado, nível de acesso etc. |
| Criar documento | `criar_documento(tipo, descricao, ...)` | Abre **Incluir Documento**, filtra o tipo e confirma dados |
| Escrever em documento | `escrever_no_documento(id, texto, modo)` | Abre **Editar Conteúdo** (`substituir` ou `acrescentar`) e salva no editor |
| Instruir doc. externo | `instruir_documento_externo(tipo, arquivo, ...)` | Seleciona **Externo**, escolhe `#selSerie`, preenche data/nome/formato e envia o arquivo via `#filArquivo` |

## Estrutura do Projeto

```text
.
├── mock_sei/                        # Simulador HTML local do SEI 4.x (zero dependências externas)
│   ├── store.py                     # Estado em memória (usuários, processos, relacionamentos, documentos)
│   ├── templates.py                 # Páginas HTML com IDs e iframes equivalentes ao SEI 4.x
│   └── server.py                    # Servidor HTTP local com suporte a upload multipart e download
├── src/sei_automation/
│   ├── config.py                    # Leitura de variáveis de ambiente (.env)
│   ├── models.py                    # Dataclasses tipadas (AtributosProcesso, ConteudoDocumento, etc.)
│   └── pages/                       # Page Objects (POM)
│       ├── login_page.py            # Tela de login (SIP/SEI)
│       ├── controle_page.py         # Controle de Processos, menu lateral e pesquisa rápida
│       ├── iniciar_processo_page.py # Escolha do tipo e abertura de novo processo
│       ├── processo_page.py         # Árvore (#ifrArvore), visualização (#ifrVisualizacao) e as 7 funções
│       └── pesquisa_page.py         # Pesquisa de processos e documentos
└── tests/
    ├── conftest.py                  # Fixtures de servidor mock, sessão autenticada e reset entre testes
    ├── test_login.py                # Cenários de autenticação (sucesso, erro e logout)
    ├── test_processo_fluxo.py       # Abertura de processo público/restrito e inclusão de documento
    ├── test_funcoes_sei.py          # Testes E2E das 7 funções solicitadas
    └── test_pesquisa.py             # Pesquisa rápida por NUP e pesquisa avançada por termo
```

## Como executar e **ver** os testes rodando

1. Instale as dependências e o navegador do Playwright:

```bash
pip install -r requirements.txt
playwright install chromium
```

2. Execute toda a suíte (headless):

```bash
pytest
```

3. **Ver o navegador executando ao vivo em câmera lenta:**

```bash
pytest --headed --slowmo 600 -k test_instruir_ler_e_baixar_documento_externo
```

4. **Executar passo a passo com o Playwright Inspector (botão Next/Resume):**

```bash
PWDEBUG=1 pytest -k test_criar_documento_escrever_e_ler_conteudo
```

5. **Gravar vídeo e Trace interativo (linha do tempo de cada clique e screenshot):**

```bash
pytest --video on --tracing on -k test_funcoes_sei
playwright show-trace test-results/<pasta-do-teste>/trace.zip
```

6. **Abrir o Mock SEI manualmente no navegador:**

```bash
python -m mock_sei.server --port 8080
# Acesse http://127.0.0.1:8080/sip/login.php (usuário: teste | senha: teste123 | órgão: MGI)
```

## Apontando para um ambiente real de homologação/treinamento do SEI

1. Copie `.env.example` para `.env`:

```bash
cp .env.example .env
```

2. Edite `.env` (nunca versione este arquivo):

```dotenv
SEI_USE_MOCK=false
SEI_BASE_URL=https://sei-treinamento.seuorgao.gov.br
SEI_USER=seu.usuario
SEI_PASSWORD=sua-senha
SEI_ORGAO=SIGLA_ORGAO
```

3. Execute os testes:

```bash
pytest
```
