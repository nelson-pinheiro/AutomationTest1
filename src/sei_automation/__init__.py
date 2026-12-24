"""Pacote de automação de interface web para o SEI com Playwright (sem uso de API do SEI)."""

from sei_automation.config import SeiConfig
from sei_automation.models import (
    AtributosProcesso,
    ConteudoDocumento,
    DocumentoInfo,
    ProcessoRelacionado,
)

__all__ = [
    "SeiConfig",
    "AtributosProcesso",
    "ConteudoDocumento",
    "DocumentoInfo",
    "ProcessoRelacionado",
]
