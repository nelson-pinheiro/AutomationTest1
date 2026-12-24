"""Testes E2E de abertura de processo e inclusão de documentos no SEI."""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from sei_automation.config import SeiConfig
from sei_automation.pages import (
    ControleProcessosPage,
    IniciarProcessoPage,
    ProcessoPage,
)


@pytest.mark.e2e
@pytest.mark.processo
def test_criar_processo_publico_e_incluir_documento(
    authenticated_page: Page,
    sei_config: SeiConfig,
) -> None:
    controle = ControleProcessosPage(authenticated_page, sei_config.base_url)
    controle.ir_para_iniciar_processo()

    iniciar = IniciarProcessoPage(authenticated_page)
    iniciar.escolher_tipo_processo("Administração Geral: Solicitação")
    iniciar.preencher_e_salvar(
        especificacao="Solicitação de acesso ao ambiente de homologação do SEI",
        interessado="Equipe de Automação QA",
        observacoes="Criado automaticamente via Playwright.",
        nivel_acesso="Público",
    )

    processo = ProcessoPage(authenticated_page)
    expect(processo.nup_arvore).to_be_visible()
    nup = processo.obter_nup()
    assert re.match(r"^\d{5}\.\d{6}/\d{4}-\d{2}$", nup), f"Formato de NUP inesperado: {nup}"

    expect(processo.frame_visualizacao.locator("#spnEspecificacao")).to_have_text(
        "Solicitação de acesso ao ambiente de homologação do SEI"
    )
    expect(processo.frame_visualizacao.locator("#spnNivelAcesso")).to_have_text("Público")

    # Inclui um documento interno (Despacho) e verifica atualização da árvore (ifrArvore)
    processo.incluir_documento(
        tipo_documento="Despacho",
        descricao="Encaminhamento inicial para análise técnica",
        conteudo="Encaminho o presente processo para análise e manifestação da equipe responsável.",
        nivel_acesso="Público",
    )

    expect(processo.frame_visualizacao.locator("#divDocumentoVisualizacao")).to_contain_text("Despacho")
    expect(processo.frame_visualizacao.locator("#spnDescricaoDocumento")).to_have_text(
        "Encaminhamento inicial para análise técnica"
    )
    expect(processo.itens_documentos_arvore.first).to_contain_text("Despacho")

    # Volta ao Controle de Processos e confirma o processo listado em Gerados
    processo.voltar_controle_processos()
    expect(controle.tabela_gerados).to_contain_text(nup)


@pytest.mark.e2e
@pytest.mark.processo
def test_criar_processo_restrito_exige_hipotese_legal(
    authenticated_page: Page,
    sei_config: SeiConfig,
) -> None:
    controle = ControleProcessosPage(authenticated_page, sei_config.base_url)
    controle.ir_para_iniciar_processo()

    iniciar = IniciarProcessoPage(authenticated_page)
    iniciar.escolher_tipo_processo("Pessoal: Férias")

    # Tenta salvar como Restrito sem informar a Hipótese Legal
    iniciar.preencher_e_salvar(
        especificacao="Alteração de férias do servidor",
        interessado="João Pereira",
        nivel_acesso="Restrito",
        hipotese_legal=None,
    )
    expect(iniciar.alerta_erro).to_be_visible()
    expect(iniciar.alerta_erro).to_contain_text("Hipótese Legal")

    # Informa a Hipótese Legal e confirma abertura com sucesso
    iniciar.preencher_e_salvar(
        especificacao="Alteração de férias do servidor",
        interessado="João Pereira",
        nivel_acesso="Restrito",
        hipotese_legal="Informação Pessoal (Art. 31 da Lei nº 12.527/2011)",
    )

    processo = ProcessoPage(authenticated_page)
    expect(processo.frame_visualizacao.locator("#spnNivelAcesso")).to_have_text("Restrito")
    expect(processo.frame_visualizacao.locator("#spnHipoteseLegal")).to_contain_text("Informação Pessoal")
