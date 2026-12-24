"""Fixtures compartilhadas para execução dos testes contra o mock local ou SEI real."""

from __future__ import annotations

from collections.abc import Generator

import pytest
from playwright.sync_api import Page, expect

from mock_sei.server import MockSeiServerRunner
from sei_automation.config import SeiConfig
from sei_automation.pages import LoginPage


@pytest.fixture(scope="session")
def sei_mock_server() -> Generator[MockSeiServerRunner | None, None, None]:
    """Inicia o servidor mock local automaticamente quando SEI_USE_MOCK=true."""
    initial_cfg = SeiConfig.from_env()
    if not initial_cfg.use_mock:
        yield None
        return

    runner = MockSeiServerRunner(host="127.0.0.1", port=0)
    runner.start()
    try:
        yield runner
    finally:
        runner.stop()


@pytest.fixture(scope="session")
def sei_config(sei_mock_server: MockSeiServerRunner | None) -> SeiConfig:
    override_url = sei_mock_server.base_url if sei_mock_server else None
    return SeiConfig.from_env(override_base_url=override_url)


@pytest.fixture(autouse=True)
def reset_mock_state(sei_mock_server: MockSeiServerRunner | None) -> None:
    """Garante isolamento entre testes restaurando os dados do mock antes de cada caso."""
    if sei_mock_server is not None:
        sei_mock_server.store.reset()


@pytest.fixture
def authenticated_page(page: Page, sei_config: SeiConfig) -> Page:
    """Retorna uma página já autenticada no Controle de Processos do SEI."""
    login = LoginPage(page, sei_config.base_url)
    login.abrir()
    login.autenticar(sei_config.usuario, sei_config.senha, sei_config.orgao)
    expect(page).to_have_url(f"{sei_config.base_url}/sei/controlador.php?acao=procedimento_controlar")
    return page
