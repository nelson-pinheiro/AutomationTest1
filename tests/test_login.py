"""Testes de autenticação (login e logout) no SEI."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from sei_automation.config import SeiConfig
from sei_automation.pages import ControleProcessosPage, LoginPage


@pytest.mark.e2e
@pytest.mark.auth
def test_login_com_credenciais_validas(page: Page, sei_config: SeiConfig) -> None:
    login = LoginPage(page, sei_config.base_url)
    login.abrir()
    login.autenticar(sei_config.usuario, sei_config.senha, sei_config.orgao)

    controle = ControleProcessosPage(page, sei_config.base_url)
    expect(page).to_have_url(f"{sei_config.base_url}/sei/controlador.php?acao=procedimento_controlar")
    expect(controle.tabela_recebidos).to_be_visible()
    expect(controle.tabela_gerados).to_be_visible()


@pytest.mark.e2e
@pytest.mark.auth
def test_login_com_senha_invalida_exibe_erro(page: Page, sei_config: SeiConfig) -> None:
    login = LoginPage(page, sei_config.base_url)
    login.abrir()
    login.autenticar(sei_config.usuario, "senha-incorreta", sei_config.orgao)

    expect(login.alerta_erro).to_be_visible()
    expect(login.alerta_erro).to_contain_text("inválidos")


@pytest.mark.e2e
@pytest.mark.auth
def test_logout_redireciona_para_login(authenticated_page: Page, sei_config: SeiConfig) -> None:
    controle = ControleProcessosPage(authenticated_page, sei_config.base_url)
    controle.sair()

    login = LoginPage(authenticated_page, sei_config.base_url)
    expect(authenticated_page).to_have_url(f"{sei_config.base_url}/sip/login.php")
    expect(login.input_usuario).to_be_visible()
