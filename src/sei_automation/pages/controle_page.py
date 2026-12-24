"""Page Object da tela de Controle de Processos e barra superior do SEI."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class ControleProcessosPage:
    """Encapsula navegação no Controle de Processos, troca de unidade e pesquisa rápida."""

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

        self.menu_lateral: Locator = page.locator("#main-menu")
        self.select_unidade: Locator = page.locator("#selInfraUnidades")
        self.input_pesquisa_rapida: Locator = page.locator("#txtPesquisaRapida")
        self.btn_sair: Locator = page.locator("#lnkInfraSairSistema")
        self.tabela_recebidos: Locator = page.locator("#tblProcessosRecebidos")
        self.tabela_gerados: Locator = page.locator("#tblProcessosGerados")

    def abrir(self) -> None:
        self.page.goto(f"{self.base_url}/sei/controlador.php?acao=procedimento_controlar")

    def ir_para_iniciar_processo(self) -> None:
        self.menu_lateral.get_by_role("link", name="Iniciar Processo").click()

    def ir_para_pesquisa(self) -> None:
        self.menu_lateral.get_by_role("link", name="Pesquisa").click()

    def trocar_unidade(self, unidade: str) -> None:
        self.select_unidade.select_option(label=unidade)

    def pesquisa_rapida(self, termo: str) -> None:
        self.input_pesquisa_rapida.fill(termo)
        self.input_pesquisa_rapida.press("Enter")

    def abrir_processo_por_nup(self, nup: str) -> None:
        self.page.get_by_role("link", name=nup).click()

    def sair(self) -> None:
        self.btn_sair.click()
