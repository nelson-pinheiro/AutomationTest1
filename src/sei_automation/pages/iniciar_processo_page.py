"""Page Object do fluxo 'Iniciar Processo' no SEI."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class IniciarProcessoPage:
    """Encapsula escolha de tipo de processo e preenchimento dos dados de abertura."""

    def __init__(self, page: Page) -> None:
        self.page = page

        self.input_filtro_tipo: Locator = page.locator("#txtFiltro")
        self.input_especificacao: Locator = page.locator("#txtDescricao")
        self.input_interessado: Locator = page.locator("#txtInteressadoProcedimento")
        self.textarea_observacoes: Locator = page.locator("#txaObservacoes")
        self.radio_publico: Locator = page.locator("#optPublico")
        self.radio_restrito: Locator = page.locator("#optRestrito")
        self.radio_sigiloso: Locator = page.locator("#optSigiloso")
        self.select_hipotese_legal: Locator = page.locator("#selHipoteseLegal")
        self.btn_salvar: Locator = page.locator("#btnSalvar")
        self.alerta_erro: Locator = page.locator("#divInfraExcecao")

    def escolher_tipo_processo(self, nome_tipo: str) -> None:
        if self.input_filtro_tipo.is_visible():
            self.input_filtro_tipo.fill(nome_tipo)
        self.page.locator("a.ancoraOpcao", has_text=nome_tipo).first.click()

    def preencher_e_salvar(
        self,
        especificacao: str,
        interessado: str = "",
        observacoes: str = "",
        nivel_acesso: str = "Público",
        hipotese_legal: str | None = None,
    ) -> None:
        self.input_especificacao.fill(especificacao)
        if interessado:
            self.input_interessado.fill(interessado)
        if observacoes:
            self.textarea_observacoes.fill(observacoes)

        nivel_norm = nivel_acesso.strip().lower()
        if nivel_norm in ("público", "publico"):
            self.radio_publico.check()
        elif nivel_norm == "restrito":
            self.radio_restrito.check()
        elif nivel_norm == "sigiloso":
            self.radio_sigiloso.check()
        else:
            raise ValueError(f"Nível de acesso inválido: {nivel_acesso}")

        if hipotese_legal:
            self.select_hipotese_legal.select_option(label=hipotese_legal)

        self.btn_salvar.click()
