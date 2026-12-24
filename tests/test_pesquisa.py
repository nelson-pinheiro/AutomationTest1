"""Testes E2E de pesquisa rápida por NUP e pesquisa avançada no SEI."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from sei_automation.config import SeiConfig
from sei_automation.pages import ControleProcessosPage, PesquisaPage, ProcessoPage


@pytest.mark.e2e
@pytest.mark.pesquisa
def test_pesquisa_rapida_por_nup_abre_processo_diretamente(
    authenticated_page: Page,
    sei_config: SeiConfig,
) -> None:
    controle = ControleProcessosPage(authenticated_page, sei_config.base_url)
    nup_existente = controle.tabela_recebidos.locator("a.processoVisualizado").first.inner_text().strip()

    controle.pesquisa_rapida(nup_existente)

    processo = ProcessoPage(authenticated_page)
    expect(processo.nup_arvore).to_contain_text(nup_existente)
    expect(processo.frame_visualizacao.locator("#spnNupProcesso")).to_have_text(nup_existente)


@pytest.mark.e2e
@pytest.mark.pesquisa
def test_pesquisa_avancada_por_termo_e_tipo(
    authenticated_page: Page,
    sei_config: SeiConfig,
) -> None:
    controle = ControleProcessosPage(authenticated_page, sei_config.base_url)
    controle.ir_para_pesquisa()

    pesquisa = PesquisaPage(authenticated_page)
    pesquisa.pesquisar(termo="Contrato", tipo_processo="Gestão de Contrato: Acompanhamento")

    expect(pesquisa.contador_resultados).to_have_text("1")
    expect(pesquisa.tabela_resultados).to_contain_text("Contrato nº 42/2026")
