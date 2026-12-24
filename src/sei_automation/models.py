"""Modelos de dados retornados pelas operações de leitura da interface do SEI."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AtributosProcesso:
    nup: str
    tipo: str
    data_autuacao: str
    especificacao: str
    interessado: str
    unidade_geradora: str
    nivel_acesso: str
    hipotese_legal: str
    observacoes: str


@dataclass(frozen=True)
class ProcessoRelacionado:
    nup: str
    tipo: str
    especificacao: str = ""
    data_autuacao: str = ""


@dataclass(frozen=True)
class DocumentoInfo:
    numero_sei: str
    tipo: str
    descricao: str
    externo: bool = False


@dataclass(frozen=True)
class ConteudoDocumento:
    numero_sei: str
    tipo: str
    descricao: str
    data_documento: str
    nivel_acesso: str
    origem: str
    conteudo: str
    formato: str = ""
    nome_arquivo: str = ""
