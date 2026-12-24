"""Page Object da tela de login do SIP/SEI."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class LoginPage:
    """Encapsula interações com a tela de autenticação do SEI (`/sip/login.php`)."""

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

        self.input_usuario: Locator = page.locator("#txtUsuario")
        self.input_senha: Locator = page.locator("#pwdSenha")
        self.select_orgao: Locator = page.locator("#selOrgao")
        self.btn_acessar: Locator = page.locator("#Acessar, #sbmAcessar, button[type='submit']").first
        self.alerta_erro: Locator = page.locator("#divInfraExcecao")

    def abrir(self) -> None:
        self.page.goto(f"{self.base_url}/sip/login.php")

    def autenticar(self, usuario: str, senha: str, orgao: str | None = None) -> None:
        self.input_usuario.fill(usuario)
        self.input_senha.fill(senha)
        if orgao and self.select_orgao.is_visible():
            self.select_orgao.select_option(label=orgao)
        self.btn_acessar.click()
