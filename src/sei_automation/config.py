"""Configuração de ambiente para execução contra o mock local ou SEI real."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class SeiConfig:
    base_url: str
    usuario: str
    senha: str
    orgao: str
    unidade: str
    use_mock: bool = True

    @classmethod
    def from_env(cls, override_base_url: str | None = None) -> "SeiConfig":
        load_dotenv()
        use_mock = os.getenv("SEI_USE_MOCK", "true").strip().lower() in ("1", "true", "yes", "sim")
        base_url = (override_base_url or os.getenv("SEI_BASE_URL", "http://127.0.0.1:8080")).rstrip("/")
        return cls(
            base_url=base_url,
            usuario=os.getenv("SEI_USER", "teste"),
            senha=os.getenv("SEI_PASSWORD", "teste123"),
            orgao=os.getenv("SEI_ORGAO", "MGI"),
            unidade=os.getenv("SEI_UNIDADE", "CGTI/MGI"),
            use_mock=use_mock,
        )
