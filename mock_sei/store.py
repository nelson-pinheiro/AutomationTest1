"""Armazenamento em memória para o servidor mock do SEI."""

from __future__ import annotations

import secrets
import threading
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


PROCESS_TYPES: list[str] = [
    "Administração Geral: Solicitação",
    "Gestão de Contrato: Acompanhamento",
    "Pessoal: Férias",
    "Tecnologia da Informação: Contratação de Solução de TI",
]

DOCUMENT_TYPES: list[str] = [
    "Despacho",
    "Memorando",
    "Nota Técnica",
    "Ofício",
    "Externo",
]

EXTERNAL_DOCUMENT_TYPES: list[str] = [
    "Anexo",
    "Certidão",
    "Contrato",
    "Nota Fiscal",
    "Ofício",
    "Relatório",
]

HIPOTESES_LEGAIS: list[str] = [
    "Informação Pessoal (Art. 31 da Lei nº 12.527/2011)",
    "Documento Preparatório (Art. 7º, § 3º, da Lei nº 12.527/2011)",
    "Sigilo Fiscal (Art. 198 do CTN)",
]

ORGAOS: list[str] = ["MGI", "TRF4", "AGU", "MEC"]
UNIDADES: list[str] = ["CGTI/MGI", "COGEP/MGI", "PROTOCOLO/MGI"]


@dataclass
class Documento:
    id: int
    numero_sei: str
    tipo: str
    descricao: str
    conteudo: str
    nivel_acesso: str
    hipotese_legal: str = ""
    assinado: bool = False
    externo: bool = False
    data_documento: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y"))
    nome_arvore: str = ""
    formato: str = "Nato-digital"
    arquivo_nome: str = ""
    arquivo_bytes: bytes = b""
    arquivo_mime: str = "text/plain; charset=utf-8"
    criado_em: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y %H:%M"))

    def label_arvore(self) -> str:
        sufixo = self.nome_arvore or self.descricao
        return f"{self.tipo} {self.numero_sei}" + (f" — {sufixo}" if sufixo else "")

    def download_payload(self) -> tuple[str, str, bytes]:
        """Retorna (nome_arquivo, mime_type, bytes) para download do documento."""
        if self.arquivo_bytes:
            nome = self.arquivo_nome or f"{self.tipo.lower().replace(' ', '_')}_{self.numero_sei}.bin"
            return nome, self.arquivo_mime or "application/octet-stream", self.arquivo_bytes
        nome = f"{self.tipo.lower().replace(' ', '_')}_{self.numero_sei}.txt"
        texto = (
            f"SEI - {self.tipo} nº {self.numero_sei}\n"
            f"Descrição: {self.descricao}\n"
            f"Data: {self.data_documento}\n"
            f"Nível de Acesso: {self.nivel_acesso}\n"
            f"{'-' * 40}\n"
            f"{self.conteudo}\n"
        )
        return nome, "text/plain; charset=utf-8", texto.encode("utf-8")


@dataclass
class Processo:
    id: int
    nup: str
    tipo: str
    especificacao: str
    interessado: str
    observacoes: str
    nivel_acesso: str
    hipotese_legal: str = ""
    unidade: str = "CGTI/MGI"
    origem: str = "gerado"  # "gerado" ou "recebido"
    documentos: list[Documento] = field(default_factory=list)
    relacionados: list[int] = field(default_factory=list)
    data_autuacao: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y"))
    criado_em: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y %H:%M"))


class MockSeiStore:
    """Mantém o estado em memória de sessões, processos, relacionamentos e documentos do mock SEI."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.users: dict[tuple[str, str], str] = {
            ("teste", "MGI"): "teste123",
            ("admin", "MGI"): "admin123",
        }
        self.sessions: dict[str, dict[str, str]] = {}
        self.processos: dict[int, Processo] = {}
        self._next_proc_id = 1
        self._next_doc_id = 100
        self.reset()

    def reset(self) -> None:
        """Restaura o estado inicial com processos, documentos e relacionamentos de exemplo."""
        with self._lock:
            self.sessions.clear()
            self.processos.clear()
            self._next_proc_id = 1
            self._next_doc_id = 100

            p1 = self._create_processo_unlocked(
                tipo="Gestão de Contrato: Acompanhamento",
                especificacao="Acompanhamento do Contrato nº 42/2026 - Suporte de TI",
                interessado="Coordenação-Geral de Tecnologia da Informação",
                observacoes="Processo inicial recebido para análise mensal.",
                nivel_acesso="Público",
                hipotese_legal="",
                unidade="CGTI/MGI",
                origem="recebido",
                data_autuacao="10/01/2026",
            )
            self._create_documento_unlocked(
                processo=p1,
                tipo="Ofício",
                descricao="Relatório Mensal de Execução",
                conteudo="Encaminha-se o relatório mensal de execução contratual para ciência e providências.",
                nivel_acesso="Público",
                data_documento="12/01/2026",
            )

            p2 = self._create_processo_unlocked(
                tipo="Pessoal: Férias",
                especificacao="Programação de férias exercício 2026",
                interessado="Maria da Silva",
                observacoes="Aguardando manifestação da chefia imediata.",
                nivel_acesso="Restrito",
                hipotese_legal=HIPOTESES_LEGAIS[0],
                unidade="CGTI/MGI",
                origem="gerado",
                data_autuacao="15/01/2026",
            )

            p3 = self._create_processo_unlocked(
                tipo="Tecnologia da Informação: Contratação de Solução de TI",
                especificacao="Estudo Técnico Preliminar - Contrato nº 42/2026",
                interessado="CGTI/MGI",
                observacoes="Processo de contratação vinculado ao acompanhamento contratual.",
                nivel_acesso="Público",
                hipotese_legal="",
                unidade="CGTI/MGI",
                origem="recebido",
                data_autuacao="05/01/2026",
            )

            # Relaciona p1 <-> p3 e p1 <-> p2 para testes de processos ligados
            self._relacionar_unlocked(p1.id, p3.id)
            self._relacionar_unlocked(p1.id, p2.id)

    def _relacionar_unlocked(self, id_a: int, id_b: int) -> bool:
        if id_a == id_b or id_a not in self.processos or id_b not in self.processos:
            return False
        if id_b not in self.processos[id_a].relacionados:
            self.processos[id_a].relacionados.append(id_b)
        if id_a not in self.processos[id_b].relacionados:
            self.processos[id_b].relacionados.append(id_a)
        return True

    def relacionar_processos(self, id_a: int, nup_destino: str) -> Optional[Processo]:
        """Relaciona um processo a outro informado pelo NUP."""
        with self._lock:
            destino = next((p for p in self.processos.values() if p.nup == nup_destino.strip()), None)
            if not destino or destino.id == id_a:
                return None
            self._relacionar_unlocked(id_a, destino.id)
            return destino

    def get_relacionados(self, processo_id: int) -> list[Processo]:
        with self._lock:
            proc = self.processos.get(processo_id)
            if not proc:
                return []
            return [self.processos[rid] for rid in proc.relacionados if rid in self.processos]

    def authenticate(self, usuario: str, senha: str, orgao: str) -> Optional[str]:
        """Valida credenciais e retorna um token de sessão em caso de sucesso."""
        with self._lock:
            expected = self.users.get((usuario.strip(), orgao.strip()))
            if expected is None or expected != senha:
                return None
            token = secrets.token_hex(16)
            self.sessions[token] = {
                "usuario": usuario.strip(),
                "orgao": orgao.strip(),
                "unidade": UNIDADES[0],
            }
            return token

    def get_session(self, token: Optional[str]) -> Optional[dict[str, str]]:
        if not token:
            return None
        with self._lock:
            session = self.sessions.get(token)
            return dict(session) if session else None

    def set_unidade(self, token: str, unidade: str) -> None:
        with self._lock:
            if token in self.sessions and unidade in UNIDADES:
                self.sessions[token]["unidade"] = unidade

    def logout(self, token: Optional[str]) -> None:
        if not token:
            return
        with self._lock:
            self.sessions.pop(token, None)

    def _create_processo_unlocked(
        self,
        tipo: str,
        especificacao: str,
        interessado: str,
        observacoes: str,
        nivel_acesso: str,
        hipotese_legal: str,
        unidade: str,
        origem: str = "gerado",
        data_autuacao: Optional[str] = None,
    ) -> Processo:
        proc_id = self._next_proc_id
        self._next_proc_id += 1
        dv = (proc_id * 17 + 11) % 97
        nup = f"00001.{proc_id:06d}/2026-{dv:02d}"
        processo = Processo(
            id=proc_id,
            nup=nup,
            tipo=tipo,
            especificacao=especificacao,
            interessado=interessado,
            observacoes=observacoes,
            nivel_acesso=nivel_acesso,
            hipotese_legal=hipotese_legal,
            unidade=unidade,
            origem=origem,
            data_autuacao=data_autuacao or datetime.now().strftime("%d/%m/%Y"),
        )
        self.processos[proc_id] = processo
        return processo

    def create_processo(
        self,
        tipo: str,
        especificacao: str,
        interessado: str,
        observacoes: str,
        nivel_acesso: str,
        hipotese_legal: str = "",
        unidade: str = "CGTI/MGI",
    ) -> Processo:
        with self._lock:
            return self._create_processo_unlocked(
                tipo=tipo,
                especificacao=especificacao,
                interessado=interessado,
                observacoes=observacoes,
                nivel_acesso=nivel_acesso,
                hipotese_legal=hipotese_legal,
                unidade=unidade,
                origem="gerado",
            )

    def _create_documento_unlocked(
        self,
        processo: Processo,
        tipo: str,
        descricao: str,
        conteudo: str,
        nivel_acesso: str,
        hipotese_legal: str = "",
        externo: bool = False,
        data_documento: Optional[str] = None,
        nome_arvore: str = "",
        formato: str = "Nato-digital",
        arquivo_nome: str = "",
        arquivo_bytes: bytes = b"",
        arquivo_mime: str = "text/plain; charset=utf-8",
    ) -> Documento:
        doc_id = self._next_doc_id
        self._next_doc_id += 1
        numero_sei = f"{doc_id:07d}"
        doc = Documento(
            id=doc_id,
            numero_sei=numero_sei,
            tipo=tipo,
            descricao=descricao,
            conteudo=conteudo,
            nivel_acesso=nivel_acesso,
            hipotese_legal=hipotese_legal,
            externo=externo,
            data_documento=data_documento or datetime.now().strftime("%d/%m/%Y"),
            nome_arvore=nome_arvore,
            formato=formato,
            arquivo_nome=arquivo_nome,
            arquivo_bytes=arquivo_bytes,
            arquivo_mime=arquivo_mime,
        )
        processo.documentos.append(doc)
        return doc

    def create_documento(
        self,
        processo_id: int,
        tipo: str,
        descricao: str,
        conteudo: str,
        nivel_acesso: str,
        hipotese_legal: str = "",
    ) -> Optional[Documento]:
        with self._lock:
            processo = self.processos.get(processo_id)
            if not processo:
                return None
            return self._create_documento_unlocked(
                processo=processo,
                tipo=tipo,
                descricao=descricao,
                conteudo=conteudo,
                nivel_acesso=nivel_acesso,
                hipotese_legal=hipotese_legal,
            )

    def create_documento_externo(
        self,
        processo_id: int,
        tipo_documento: str,
        data_documento: str,
        nome_arvore: str,
        formato: str,
        nivel_acesso: str,
        hipotese_legal: str,
        arquivo_nome: str,
        arquivo_bytes: bytes,
        arquivo_mime: str = "application/octet-stream",
    ) -> Optional[Documento]:
        with self._lock:
            processo = self.processos.get(processo_id)
            if not processo:
                return None
            texto_preview = ""
            if arquivo_mime.startswith("text/") or arquivo_nome.lower().endswith((".txt", ".csv", ".md", ".json")):
                try:
                    texto_preview = arquivo_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    texto_preview = f"[Arquivo binário: {arquivo_nome} ({len(arquivo_bytes)} bytes)]"
            else:
                texto_preview = f"[Arquivo externo anexado: {arquivo_nome} ({len(arquivo_bytes)} bytes)]"

            return self._create_documento_unlocked(
                processo=processo,
                tipo=tipo_documento,
                descricao=nome_arvore or arquivo_nome,
                conteudo=texto_preview,
                nivel_acesso=nivel_acesso,
                hipotese_legal=hipotese_legal,
                externo=True,
                data_documento=data_documento,
                nome_arvore=nome_arvore,
                formato=formato,
                arquivo_nome=arquivo_nome,
                arquivo_bytes=arquivo_bytes,
                arquivo_mime=arquivo_mime,
            )

    def update_documento_conteudo(self, processo_id: int, documento_id: int, novo_conteudo: str) -> Optional[Documento]:
        with self._lock:
            processo = self.processos.get(processo_id)
            if not processo:
                return None
            doc = next((d for d in processo.documentos if d.id == documento_id), None)
            if not doc or doc.externo:
                return None
            doc.conteudo = novo_conteudo
            return doc

    def list_processos(self) -> list[Processo]:
        with self._lock:
            return list(self.processos.values())

    def get_processo(self, processo_id: int) -> Optional[Processo]:
        with self._lock:
            return self.processos.get(processo_id)

    def find_by_nup(self, nup: str) -> Optional[Processo]:
        target = nup.strip()
        with self._lock:
            for proc in self.processos.values():
                if proc.nup == target:
                    return proc
        return None

    def search(self, query: str = "", tipo: str = "") -> list[Processo]:
        q = query.strip().lower()
        t = tipo.strip().lower()
        results: list[Processo] = []
        with self._lock:
            for proc in self.processos.values():
                if t and proc.tipo.lower() != t:
                    continue
                if not q:
                    results.append(proc)
                    continue
                haystack = " ".join(
                    [
                        proc.nup,
                        proc.tipo,
                        proc.especificacao,
                        proc.interessado,
                        proc.observacoes,
                        " ".join(
                            f"{d.numero_sei} {d.tipo} {d.descricao} {d.nome_arvore} {d.conteudo}"
                            for d in proc.documentos
                        ),
                    ]
                ).lower()
                if q in haystack:
                    results.append(proc)
        return results
