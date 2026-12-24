"""Page Object da área de trabalho do processo no SEI (ifrArvore + ifrVisualizacao).

Todas as operações interagem exclusivamente com a interface web no navegador
via Playwright (sem uso de WebServices/API do SEI).
"""

from __future__ import annotations

from pathlib import Path

from playwright.sync_api import FrameLocator, Locator, Page

from sei_automation.models import (
    AtributosProcesso,
    ConteudoDocumento,
    DocumentoInfo,
    ProcessoRelacionado,
)


class ProcessoPage:
    """Gerencia interações com os dois iframes centrais do SEI: árvore e visualização."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.frame_arvore: FrameLocator = page.frame_locator("#ifrArvore")
        self.frame_visualizacao: FrameLocator = page.frame_locator("#ifrVisualizacao")

        self.nup_arvore: Locator = self.frame_arvore.locator("#lnkProcessoRaiz")
        self.itens_documentos_arvore: Locator = self.frame_arvore.locator("#ulDocumentosArvore a.infraArvoreNo")
        self.itens_relacionados_arvore: Locator = self.frame_arvore.locator("#ulProcessosRelacionados a.ancoraRelacionamento")
        self.btn_incluir_documento: Locator = self.frame_visualizacao.locator("a[title='Incluir Documento']")
        self.btn_consultar_processo: Locator = self.frame_visualizacao.locator("a[title='Consultar/Alterar Processo']")
        self.btn_relacionamentos: Locator = self.frame_visualizacao.locator("a[title='Relacionamentos do Processo']")
        self.btn_editar_conteudo: Locator = self.frame_visualizacao.locator("a[title='Editar Conteúdo']")
        self.btn_baixar_documento: Locator = self.frame_visualizacao.locator("a[title='Baixar Documento']")
        self.link_voltar_controle: Locator = page.locator("#lnkControleProcessos")

    def obter_nup(self) -> str:
        """Retorna o número único de protocolo (NUP) exibido na raiz da árvore."""
        texto = self.nup_arvore.inner_text().strip()
        return texto.split()[-1]

    def clicar_processo_raiz(self) -> None:
        self.nup_arvore.click()

    def abrir_documento_na_arvore(self, identificador: str) -> None:
        """Clica em um documento na árvore pelo número SEI, tipo ou texto parcial."""
        por_numero = self.frame_arvore.locator(f"#ulDocumentosArvore a[data-numero-sei='{identificador}']")
        if por_numero.count() > 0:
            por_numero.first.click()
            return
        self.itens_documentos_arvore.filter(has_text=identificador).first.click()

    def voltar_controle_processos(self) -> None:
        self.link_voltar_controle.click()

    # ------------------------------------------------------------------
    # 1. Saber atributos do processo (tipo, criação/autuação, etc.)
    # ------------------------------------------------------------------
    def obter_atributos_processo(self) -> AtributosProcesso:
        """Abre 'Consultar/Alterar Processo' na interface e lê todos os atributos do processo."""
        self.clicar_processo_raiz()
        self.btn_consultar_processo.click()
        self.frame_visualizacao.locator("#divConsultaProcesso").wait_for(state="visible")

        atributos = AtributosProcesso(
            nup=self.frame_visualizacao.locator("#txtProtocolo").input_value().strip(),
            tipo=self.frame_visualizacao.locator("#txtTipoProcedimento").input_value().strip(),
            data_autuacao=self.frame_visualizacao.locator("#txtDataAutuacao").input_value().strip(),
            especificacao=self.frame_visualizacao.locator("#txtDescricao").input_value().strip(),
            interessado=self.frame_visualizacao.locator("#txtInteressadoProcedimento").input_value().strip(),
            unidade_geradora=self.frame_visualizacao.locator("#txtUnidadeGeradora").input_value().strip(),
            nivel_acesso=self.frame_visualizacao.locator("#txtNivelAcesso").input_value().strip(),
            hipotese_legal=self.frame_visualizacao.locator("#txtHipoteseLegal").input_value().strip(),
            observacoes=self.frame_visualizacao.locator("#txaObservacoes").input_value().strip(),
        )
        # Retorna à visualização padrão do processo
        self.clicar_processo_raiz()
        return atributos

    # ------------------------------------------------------------------
    # 2. Saber quais processos estão ligados (relacionados) a um processo
    # ------------------------------------------------------------------
    def listar_processos_relacionados(self) -> list[ProcessoRelacionado]:
        """Abre 'Relacionamentos do Processo' na interface e lê os processos ligados."""
        self.clicar_processo_raiz()
        self.btn_relacionamentos.click()
        self.frame_visualizacao.locator("#divRelacionamentosProcesso").wait_for(state="visible")

        relacionados: list[ProcessoRelacionado] = []
        linhas = self.frame_visualizacao.locator("#tblProcessosRelacionados tbody tr")
        for i in range(linhas.count()):
            celulas = linhas.nth(i).locator("td")
            if celulas.count() < 4:
                continue
            relacionados.append(
                ProcessoRelacionado(
                    nup=celulas.nth(0).inner_text().strip(),
                    tipo=celulas.nth(1).inner_text().strip(),
                    especificacao=celulas.nth(2).inner_text().strip(),
                    data_autuacao=celulas.nth(3).inner_text().strip(),
                )
            )
        self.clicar_processo_raiz()
        return relacionados

    def relacionar_processo(self, nup_destino: str) -> None:
        """Liga outro processo (pelo NUP) ao processo atual via tela de Relacionamentos."""
        self.clicar_processo_raiz()
        self.btn_relacionamentos.click()
        self.frame_visualizacao.locator("#txtProcedimentoDestino").fill(nup_destino)
        self.frame_visualizacao.locator("#btnAdicionarRelacionamento").click()
        self.frame_visualizacao.locator("#tblProcessosRelacionados").wait_for(state="visible")

    # ------------------------------------------------------------------
    # 3. Criar documento interno de um determinado tipo
    # ------------------------------------------------------------------
    def criar_documento(
        self,
        tipo_documento: str,
        descricao: str,
        conteudo: str = "",
        nivel_acesso: str = "Público",
        hipotese_legal: str | None = None,
    ) -> DocumentoInfo:
        """Cria um documento interno do tipo informado e retorna seus dados (incluindo número SEI)."""
        self.btn_incluir_documento.click()

        filtro = self.frame_visualizacao.locator("#txtFiltro")
        if filtro.is_visible():
            filtro.fill(tipo_documento)
        self.frame_visualizacao.locator("a.ancoraOpcao", has_text=tipo_documento).first.click()

        self.frame_visualizacao.locator("#txtDescricao").fill(descricao)
        if conteudo:
            self.frame_visualizacao.locator("#txaConteudo").fill(conteudo)

        nivel_norm = nivel_acesso.strip().lower()
        if nivel_norm in ("público", "publico"):
            self.frame_visualizacao.locator("#optPublico").check()
        elif nivel_norm == "restrito":
            self.frame_visualizacao.locator("#optRestrito").check()
        else:
            raise ValueError(f"Nível de acesso inválido para documento: {nivel_acesso}")

        if hipotese_legal:
            self.frame_visualizacao.locator("#selHipoteseLegal").select_option(label=hipotese_legal)

        self.frame_visualizacao.locator("#btnSalvar").click()
        self.frame_visualizacao.locator("#divDocumentoVisualizacao").wait_for(state="visible")

        numero_sei = self.frame_visualizacao.locator("#spnNumeroSei").inner_text().strip()
        tipo = self.frame_visualizacao.locator("#spnTipoDocumento").inner_text().strip()
        desc = self.frame_visualizacao.locator("#spnDescricaoDocumento").inner_text().strip()
        return DocumentoInfo(numero_sei=numero_sei, tipo=tipo, descricao=desc, externo=False)

    # Alias mantido para compatibilidade com testes iniciais
    incluir_documento = criar_documento

    # ------------------------------------------------------------------
    # 4. Escrever num documento já criado
    # ------------------------------------------------------------------
    def escrever_no_documento(
        self,
        identificador_documento: str,
        texto: str,
        modo: str = "substituir",
    ) -> None:
        """Abre o editor de um documento interno existente e salva o texto informado.

        Args:
            identificador_documento: Número SEI, tipo ou trecho do título na árvore.
            texto: Conteúdo a escrever.
            modo: 'substituir' (padrão) ou 'acrescentar' (anexa ao final em nova linha).
        """
        self.abrir_documento_na_arvore(identificador_documento)
        self.btn_editar_conteudo.click()

        editor = self.frame_visualizacao.locator("#txaEditorConteudo")
        editor.wait_for(state="visible")
        if modo == "acrescentar":
            atual = editor.input_value()
            novo_texto = f"{atual}\n{texto}" if atual else texto
        elif modo == "substituir":
            novo_texto = texto
        else:
            raise ValueError(f"Modo inválido: {modo}. Use 'substituir' ou 'acrescentar'.")

        editor.fill(novo_texto)
        self.frame_visualizacao.locator("#btnSalvarEditor").click()
        self.frame_visualizacao.locator("#divDocumentoVisualizacao").wait_for(state="visible")

    # ------------------------------------------------------------------
    # 5. Ler documento (metadados + conteúdo)
    # ------------------------------------------------------------------
    def ler_documento(self, identificador_documento: str) -> ConteudoDocumento:
        """Abre um documento na árvore do processo e extrai seus metadados e texto."""
        self.abrir_documento_na_arvore(identificador_documento)
        self.frame_visualizacao.locator("#divDocumentoVisualizacao").wait_for(state="visible")

        formato_loc = self.frame_visualizacao.locator("#spnFormatoDocumento")
        arquivo_loc = self.frame_visualizacao.locator("#spnNomeArquivo")

        return ConteudoDocumento(
            numero_sei=self.frame_visualizacao.locator("#spnNumeroSei").inner_text().strip(),
            tipo=self.frame_visualizacao.locator("#spnTipoDocumento").inner_text().strip(),
            descricao=self.frame_visualizacao.locator("#spnDescricaoDocumento").inner_text().strip(),
            data_documento=self.frame_visualizacao.locator("#spnDataDocumento").inner_text().strip(),
            nivel_acesso=self.frame_visualizacao.locator("#spnNivelAcessoDocumento").inner_text().strip(),
            origem=self.frame_visualizacao.locator("#spnOrigemDocumento").inner_text().strip(),
            conteudo=self.frame_visualizacao.locator("#divConteudoDocumento").inner_text(),
            formato=formato_loc.inner_text().strip() if formato_loc.count() > 0 else "",
            nome_arquivo=arquivo_loc.inner_text().strip() if arquivo_loc.count() > 0 else "",
        )

    # ------------------------------------------------------------------
    # 6. Baixar documento (via evento de download do navegador)
    # ------------------------------------------------------------------
    def baixar_documento(self, identificador_documento: str, destino: Path) -> Path:
        """Abre o documento e aciona o download pelo navegador, salvando no caminho indicado.

        Se `destino` for um diretório, o arquivo é salvo com o nome sugerido pelo servidor.
        """
        self.abrir_documento_na_arvore(identificador_documento)
        self.btn_baixar_documento.wait_for(state="visible")

        with self.page.expect_download() as download_info:
            self.btn_baixar_documento.click()
        download = download_info.value

        destino_path = Path(destino)
        if destino_path.is_dir():
            destino_final = destino_path / download.suggested_filename
        else:
            destino_path.parent.mkdir(parents=True, exist_ok=True)
            destino_final = destino_path

        download.save_as(str(destino_final))
        return destino_final

    # ------------------------------------------------------------------
    # 7. Instruir (registrar) um documento externo de um determinado tipo
    # ------------------------------------------------------------------
    def instruir_documento_externo(
        self,
        tipo_documento: str,
        arquivo: str | Path,
        data_documento: str,
        numero_nome_arvore: str = "",
        formato: str = "Nato-digital",
        nivel_acesso: str = "Público",
        hipotese_legal: str | None = None,
    ) -> DocumentoInfo:
        """Inclui um Documento Externo via formulário web + upload `<input type="file">`."""
        arquivo_path = Path(arquivo)
        if not arquivo_path.is_file():
            raise FileNotFoundError(f"Arquivo para upload não encontrado: {arquivo_path}")

        self.btn_incluir_documento.click()

        filtro = self.frame_visualizacao.locator("#txtFiltro")
        if filtro.is_visible():
            filtro.fill("Externo")
        self.frame_visualizacao.locator("a.ancoraOpcao", has_text="Externo").first.click()

        self.frame_visualizacao.locator("#selSerie").select_option(label=tipo_documento)
        self.frame_visualizacao.locator("#txtDataElaboracao").fill(data_documento)
        if numero_nome_arvore:
            self.frame_visualizacao.locator("#txtNumero").fill(numero_nome_arvore)

        formato_norm = formato.strip().lower()
        if "nato" in formato_norm:
            self.frame_visualizacao.locator("#optNato").check()
        else:
            self.frame_visualizacao.locator("#optDigitalizado").check()

        self.frame_visualizacao.locator("#filArquivo").set_input_files(str(arquivo_path))

        nivel_norm = nivel_acesso.strip().lower()
        if nivel_norm in ("público", "publico"):
            self.frame_visualizacao.locator("#optPublico").check()
        elif nivel_norm == "restrito":
            self.frame_visualizacao.locator("#optRestrito").check()
        else:
            raise ValueError(f"Nível de acesso inválido: {nivel_acesso}")

        if hipotese_legal:
            self.frame_visualizacao.locator("#selHipoteseLegal").select_option(label=hipotese_legal)

        self.frame_visualizacao.locator("#btnSalvar").click()
        self.frame_visualizacao.locator("#divDocumentoVisualizacao").wait_for(state="visible")

        numero_sei = self.frame_visualizacao.locator("#spnNumeroSei").inner_text().strip()
        tipo = self.frame_visualizacao.locator("#spnTipoDocumento").inner_text().strip()
        desc = self.frame_visualizacao.locator("#spnDescricaoDocumento").inner_text().strip()
        return DocumentoInfo(numero_sei=numero_sei, tipo=tipo, descricao=desc, externo=True)
