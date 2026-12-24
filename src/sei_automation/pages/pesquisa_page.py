"""Page Object da tela de Pesquisa de Processos no SEI."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class PesquisaPage:
    """Encapsula busca por texto/NUP e filtro por tipo de processo."""

    def __init__(self, page: Page) -> None:
        self.page = page

        self.input_pesquisa: Locator = page.locator("#txtPesquisa")
        self.select_tipo: Locator = page.locator("#selTipoProcedimentoPesquisa")
        self.btn_pesquisar: Locator = page.locator("#sbmPesquisar")
        self.tabela_resultados: Locator = page.locator("#tblResultadoPesquisa")
        self.contador_resultados: Locator = page.locator("#spnQtdResultados")

    def pesquisar(self, termo: str = "", tipo_processo: str | None = None) -> None:
        self.input_pesquisa.fill(termo)
        if tipo_processo is not None:
            self.select_tipo.select_option(label=tipo_processo)
        self.btn_pesquisar.click()

    def abrir_resultado_por_nup(self, nup: str) -> None:
        self.tabela_resultados.get_by_role("link", name=nup).click()
