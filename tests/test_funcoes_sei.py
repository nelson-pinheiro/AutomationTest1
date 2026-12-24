"""Testes E2E (100% via interface web com Playwright) das 7 funções principais do SEI:

1. Saber atributos do processo (tipo, data de criação/autuação, etc.)
2. Saber quais processos estão ligados (relacionados) a um processo
3. Criar documento de um determinado tipo
4. Escrever num documento já criado
5. Ler documento
6. Baixar documento
7. Instruir (registrar) um documento externo de um determinado tipo
"""

from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from sei_automation.config import SeiConfig
from sei_automation.pages import ControleProcessosPage, ProcessoPage


def _abrir_primeiro_processo_recebido(page: Page, sei_config: SeiConfig) -> ProcessoPage:
    controle = ControleProcessosPage(page, sei_config.base_url)
    nup = controle.tabela_recebidos.locator("a.processoVisualizado").first.inner_text().strip()
    controle.abrir_processo_por_nup(nup)
    processo = ProcessoPage(page)
    expect(processo.nup_arvore).to_contain_text(nup)
    return processo


@pytest.mark.e2e
@pytest.mark.processo
def test_saber_atributos_do_processo(authenticated_page: Page, sei_config: SeiConfig) -> None:
    processo = _abrir_primeiro_processo_recebido(authenticated_page, sei_config)

    atributos = processo.obter_atributos_processo()

    assert atributos.nup == "00001.000001/2026-28"
    assert atributos.tipo == "Gestão de Contrato: Acompanhamento"
    assert atributos.data_autuacao == "10/01/2026"
    assert "Contrato nº 42/2026" in atributos.especificacao
    assert atributos.interessado == "Coordenação-Geral de Tecnologia da Informação"
    assert atributos.unidade_geradora == "CGTI/MGI"
    assert atributos.nivel_acesso == "Público"


@pytest.mark.e2e
@pytest.mark.processo
def test_saber_processos_relacionados(authenticated_page: Page, sei_config: SeiConfig) -> None:
    processo = _abrir_primeiro_processo_recebido(authenticated_page, sei_config)

    relacionados = processo.listar_processos_relacionados()

    assert len(relacionados) == 2
    nups = {r.nup for r in relacionados}
    tipos = {r.tipo for r in relacionados}
    assert "00001.000002/2026-45" in nups
    assert "00001.000003/2026-62" in nups
    assert "Pessoal: Férias" in tipos
    assert "Tecnologia da Informação: Contratação de Solução de TI" in tipos
    # Também confirma que os relacionamentos aparecem na árvore lateral (ifrArvore)
    expect(processo.itens_relacionados_arvore).to_have_count(2)


@pytest.mark.e2e
@pytest.mark.processo
def test_criar_documento_escrever_e_ler_conteudo(authenticated_page: Page, sei_config: SeiConfig) -> None:
    processo = _abrir_primeiro_processo_recebido(authenticated_page, sei_config)

    # 1) Cria documento de tipo específico
    doc_criado = processo.criar_documento(
        tipo_documento="Nota Técnica",
        descricao="Análise de conformidade técnica",
        conteudo="Rascunho inicial.",
        nivel_acesso="Público",
    )
    assert doc_criado.tipo == "Nota Técnica"
    assert doc_criado.externo is False
    assert doc_criado.numero_sei.isdigit()

    # 2) Escreve (substitui) conteúdo no documento já criado
    processo.escrever_no_documento(
        doc_criado.numero_sei,
        "1. Trata-se de análise técnica do contrato vigente.",
        modo="substituir",
    )
    # 3) Acrescenta segundo parágrafo no mesmo documento
    processo.escrever_no_documento(
        doc_criado.numero_sei,
        "2. Conclui-se pela regularidade da execução.",
        modo="acrescentar",
    )

    # 4) Lê o documento pela interface e valida conteúdo atualizado
    doc_lido = processo.ler_documento(doc_criado.numero_sei)
    assert doc_lido.numero_sei == doc_criado.numero_sei
    assert doc_lido.tipo == "Nota Técnica"
    assert doc_lido.origem == "Interno"
    assert "1. Trata-se de análise técnica do contrato vigente." in doc_lido.conteudo
    assert "2. Conclui-se pela regularidade da execução." in doc_lido.conteudo


@pytest.mark.e2e
@pytest.mark.processo
def test_ler_e_baixar_documento_interno(
    authenticated_page: Page,
    sei_config: SeiConfig,
    tmp_path: Path,
) -> None:
    processo = _abrir_primeiro_processo_recebido(authenticated_page, sei_config)

    doc = processo.ler_documento("Ofício")
    assert doc.tipo == "Ofício"
    assert "relatório mensal de execução contratual" in doc.conteudo

    arquivo_baixado = processo.baixar_documento(doc.numero_sei, tmp_path)
    assert arquivo_baixado.is_file()
    conteudo_arquivo = arquivo_baixado.read_text(encoding="utf-8")
    assert doc.numero_sei in conteudo_arquivo
    assert "relatório mensal de execução contratual" in conteudo_arquivo


@pytest.mark.e2e
@pytest.mark.processo
def test_instruir_ler_e_baixar_documento_externo(
    authenticated_page: Page,
    sei_config: SeiConfig,
    tmp_path: Path,
) -> None:
    processo = _abrir_primeiro_processo_recebido(authenticated_page, sei_config)

    # Prepara um arquivo local para instruir como Documento Externo (ex: Nota Fiscal)
    arquivo_origem = tmp_path / "nota_fiscal_2026_001.pdf"
    bytes_originais = b"%PDF-1.4\n% Mock Nota Fiscal 2026-001 - Valor R$ 15.000,00\n%%EOF\n"
    arquivo_origem.write_bytes(bytes_originais)

    doc_externo = processo.instruir_documento_externo(
        tipo_documento="Nota Fiscal",
        arquivo=arquivo_origem,
        data_documento="24/12/2026",
        numero_nome_arvore="NF 2026/001",
        formato="Nato-digital",
        nivel_acesso="Público",
    )

    assert doc_externo.tipo == "Nota Fiscal"
    assert doc_externo.externo is True
    expect(processo.itens_documentos_arvore.filter(has_text="NF 2026/001")).to_be_visible()

    # Lê os metadados do documento externo pela interface
    lido = processo.ler_documento(doc_externo.numero_sei)
    assert lido.origem == "Externo"
    assert lido.formato == "Nato-digital"
    assert lido.data_documento == "24/12/2026"
    assert lido.nome_arquivo == "nota_fiscal_2026_001.pdf"

    # Baixa o documento externo via navegador e valida integridade byte a byte
    pasta_download = tmp_path / "downloads"
    pasta_download.mkdir()
    arquivo_baixado = processo.baixar_documento(doc_externo.numero_sei, pasta_download)

    assert arquivo_baixado.name == "nota_fiscal_2026_001.pdf"
    assert arquivo_baixado.read_bytes() == bytes_originais
