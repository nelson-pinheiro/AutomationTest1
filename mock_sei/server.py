"""Servidor HTTP leve para o mock local do SEI 4.x."""

from __future__ import annotations

import argparse
import threading
from email.parser import BytesParser
from email.policy import default as email_default_policy
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional
from urllib.parse import parse_qs, urlparse

from mock_sei.store import MockSeiStore
from mock_sei.templates import (
    render_arvore,
    render_consultar_processo,
    render_controle_processos,
    render_documento_escolher_tipo,
    render_documento_externo,
    render_documento_gerar,
    render_editor_documento,
    render_escolher_tipo_processo,
    render_gerar_processo,
    render_login,
    render_pesquisa,
    render_processo_trabalhar,
    render_relacionamentos_processo,
    render_visualizacao_processo,
)

SESSION_COOKIE = "SEI_MOCK_SESSION"


class MockSeiHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], store: Optional[MockSeiStore] = None) -> None:
        self.store = store or MockSeiStore()
        super().__init__(server_address, MockSeiRequestHandler)


class MockSeiRequestHandler(BaseHTTPRequestHandler):
    server: MockSeiHTTPServer

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def _get_session_token(self) -> Optional[str]:
        raw_cookie = self.headers.get("Cookie")
        if not raw_cookie:
            return None
        jar = cookies.SimpleCookie()
        jar.load(raw_cookie)
        morsel = jar.get(SESSION_COOKIE)
        return morsel.value if morsel else None

    def _require_session(self) -> Optional[dict[str, str]]:
        session = self.server.store.get_session(self._get_session_token())
        if not session:
            self._redirect("/sip/login.php")
            return None
        return session

    def _send_html(self, html: str, status: int = 200, extra_headers: Optional[dict[str, str]] = None) -> None:
        body = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _send_download(self, filename: str, mime_type: str, payload: bytes) -> None:
        safe_name = filename.replace('"', "")
        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Disposition", f'attachment; filename="{safe_name}"')
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _redirect(self, location: str, extra_headers: Optional[dict[str, str]] = None) -> None:
        self.send_response(302)
        self.send_header("Location", location)
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()

    def _read_form(self) -> dict[str, str]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else ""
        parsed = parse_qs(raw, keep_blank_values=True)
        return {k: v[0] for k, v in parsed.items()}

    def _read_multipart(self) -> tuple[dict[str, str], dict[str, tuple[str, str, bytes]]]:
        """Faz parse de `multipart/form-data` sem dependências externas."""
        content_type = self.headers.get("Content-Type", "")
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b""
        header_block = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
        msg = BytesParser(policy=email_default_policy).parsebytes(header_block + body)

        fields: dict[str, str] = {}
        files: dict[str, tuple[str, str, bytes]] = {}
        if not msg.is_multipart():
            return fields, files

        for part in msg.iter_parts():
            name = part.get_param("name", header="content-disposition")
            if not name:
                continue
            filename = part.get_filename()
            payload = part.get_payload(decode=True) or b""
            if filename:
                files[name] = (filename, part.get_content_type(), payload)
            else:
                fields[name] = payload.decode("utf-8", errors="replace")
        return fields, files

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        qs = {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if path == "/health":
            body = b'{"status":"ok"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path in ("/", "/sei", "/sei/", "/sip", "/sip/"):
            self._redirect("/sip/login.php")
            return

        if path == "/sip/login.php":
            self._send_html(render_login())
            return

        if path == "/sei/controlador.php":
            acao = qs.get("acao", "procedimento_controlar")
            if acao == "sair":
                self.server.store.logout(self._get_session_token())
                self._redirect(
                    "/sip/login.php",
                    {"Set-Cookie": f"{SESSION_COOKIE}=; Path=/; Max-Age=0"},
                )
                return

            session = self._require_session()
            if not session:
                return

            if acao == "procedimento_controlar":
                self._send_html(render_controle_processos(session, self.server.store.list_processos()))
                return

            if acao == "procedimento_escolher_tipo":
                self._send_html(render_escolher_tipo_processo(session))
                return

            if acao == "procedimento_gerar":
                tipo = qs.get("tipo", "Administração Geral: Solicitação")
                self._send_html(render_gerar_processo(session, tipo))
                return

            if acao == "procedimento_trabalhar":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                self._send_html(render_processo_trabalhar(session, proc))
                return

            if acao == "procedimento_visualizar":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                relacionados = self.server.store.get_relacionados(proc.id)
                self._send_html(render_arvore(proc, relacionados))
                return

            if acao == "arvore_visualizar":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                doc_id_raw = qs.get("id_documento")
                doc = None
                if doc_id_raw:
                    doc_id = int(doc_id_raw)
                    doc = next((d for d in proc.documentos if d.id == doc_id), None)
                reload_arvore = qs.get("reload_arvore") == "1"
                self._send_html(render_visualizacao_processo(proc, documento=doc, reload_arvore=reload_arvore))
                return

            if acao == "procedimento_consultar":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                self._send_html(render_consultar_processo(proc))
                return

            if acao == "procedimento_relacionar":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                relacionados = self.server.store.get_relacionados(proc.id)
                reload_arvore = qs.get("reload_arvore") == "1"
                self._send_html(render_relacionamentos_processo(proc, relacionados, reload_arvore=reload_arvore))
                return

            if acao == "documento_escolher_tipo":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                self._send_html(render_documento_escolher_tipo(proc))
                return

            if acao == "documento_gerar":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                tipo = qs.get("tipo", "Despacho")
                self._send_html(render_documento_gerar(proc, tipo))
                return

            if acao == "documento_receber":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                self._send_html(render_documento_externo(proc))
                return

            if acao == "editor_montar":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                doc_id = int(qs.get("id_documento", "0"))
                doc = next((d for d in proc.documentos if d.id == doc_id), None) if proc else None
                if not proc or not doc or doc.externo:
                    self._send_html("<h1>Documento não editável</h1>", status=404)
                    return
                self._send_html(render_editor_documento(proc, doc))
                return

            if acao == "documento_download_anexo":
                proc = self.server.store.get_processo(int(qs.get("id_procedimento", "0")))
                doc_id = int(qs.get("id_documento", "0"))
                doc = next((d for d in proc.documentos if d.id == doc_id), None) if proc else None
                if not proc or not doc:
                    self._send_html("<h1>Documento não encontrado</h1>", status=404)
                    return
                filename, mime_type, payload = doc.download_payload()
                self._send_download(filename, mime_type, payload)
                return

            if acao == "protocolo_pesquisar":
                query = qs.get("q", "").strip()
                tipo = qs.get("tipo", "").strip()
                if qs.get("rapida") == "1" and query:
                    exact = self.server.store.find_by_nup(query)
                    if exact:
                        self._redirect(f"/sei/controlador.php?acao=procedimento_trabalhar&id_procedimento={exact.id}")
                        return
                resultados = self.server.store.search(query=query, tipo=tipo)
                self._send_html(render_pesquisa(session, query, tipo, resultados))
                return

        self._send_html("<h1>404 - Página não encontrada no Mock SEI</h1>", status=404)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        qs = {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if path == "/__mock__/reset":
            self.server.store.reset()
            self._send_html("OK", status=200)
            return

        if path == "/sip/login.php":
            form = self._read_form()
            usuario = form.get("txtUsuario", "")
            senha = form.get("pwdSenha", "")
            orgao = form.get("selOrgao", "MGI")
            token = self.server.store.authenticate(usuario, senha, orgao)
            if not token:
                self._send_html(
                    render_login(error="Usuário ou senha inválidos.", usuario=usuario, orgao=orgao),
                    status=401,
                )
                return
            self._redirect(
                "/sei/controlador.php?acao=procedimento_controlar",
                {"Set-Cookie": f"{SESSION_COOKIE}={token}; Path=/; HttpOnly"},
            )
            return

        if path == "/sei/controlador.php":
            session = self._require_session()
            if not session:
                return
            acao = qs.get("acao", "")

            if acao == "documento_receber":
                fields, files = self._read_multipart()
                proc_id = int(fields.get("id_procedimento", "0"))
                proc = self.server.store.get_processo(proc_id)
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return

                tipo_doc = fields.get("selSerie", "").strip()
                data_doc = fields.get("txtDataElaboracao", "").strip()
                nome_arvore = fields.get("txtNumero", "").strip()
                formato = fields.get("rdoFormato", "Nato-digital").strip()
                nivel_acesso = fields.get("rdoNivelAcesso", "Público").strip()
                hipotese_legal = fields.get("selHipoteseLegal", "").strip()
                uploaded = files.get("filArquivo")

                if not tipo_doc:
                    self._send_html(render_documento_externo(proc, error="Selecione o Tipo do Documento."), status=400)
                    return
                if not data_doc:
                    self._send_html(render_documento_externo(proc, error="Informe a Data do Documento."), status=400)
                    return
                if not uploaded:
                    self._send_html(render_documento_externo(proc, error="Anexe um arquivo para o documento externo."), status=400)
                    return
                if nivel_acesso == "Restrito" and not hipotese_legal:
                    self._send_html(
                        render_documento_externo(proc, error="Informe a Hipótese Legal para documento restrito."),
                        status=400,
                    )
                    return

                arquivo_nome, arquivo_mime, arquivo_bytes = uploaded
                doc = self.server.store.create_documento_externo(
                    processo_id=proc.id,
                    tipo_documento=tipo_doc,
                    data_documento=data_doc,
                    nome_arvore=nome_arvore,
                    formato=formato,
                    nivel_acesso=nivel_acesso,
                    hipotese_legal=hipotese_legal,
                    arquivo_nome=arquivo_nome,
                    arquivo_bytes=arquivo_bytes,
                    arquivo_mime=arquivo_mime,
                )
                assert doc is not None
                self._redirect(
                    f"/sei/controlador.php?acao=arvore_visualizar&id_procedimento={proc.id}"
                    f"&id_documento={doc.id}&reload_arvore=1"
                )
                return

            form = self._read_form()

            if acao == "trocar_unidade":
                token = self._get_session_token()
                if token:
                    self.server.store.set_unidade(token, form.get("selInfraUnidades", ""))
                self._redirect("/sei/controlador.php?acao=procedimento_controlar")
                return

            if acao == "procedimento_gerar":
                tipo = form.get("tipo", "Administração Geral: Solicitação")
                especificacao = form.get("txtDescricao", "").strip()
                interessado = form.get("txtInteressadoProcedimento", "").strip()
                observacoes = form.get("txaObservacoes", "").strip()
                nivel_acesso = form.get("rdoNivelAcesso", "Público")
                hipotese_legal = form.get("selHipoteseLegal", "").strip()

                if not especificacao:
                    self._send_html(render_gerar_processo(session, tipo, error="Informe a Especificação."), status=400)
                    return
                if nivel_acesso in ("Restrito", "Sigiloso") and not hipotese_legal:
                    self._send_html(
                        render_gerar_processo(
                            session,
                            tipo,
                            error="Informe a Hipótese Legal para processo restrito ou sigiloso.",
                        ),
                        status=400,
                    )
                    return

                proc = self.server.store.create_processo(
                    tipo=tipo,
                    especificacao=especificacao,
                    interessado=interessado,
                    observacoes=observacoes,
                    nivel_acesso=nivel_acesso,
                    hipotese_legal=hipotese_legal,
                    unidade=session["unidade"],
                )
                self._redirect(f"/sei/controlador.php?acao=procedimento_trabalhar&id_procedimento={proc.id}")
                return

            if acao == "procedimento_relacionar":
                proc_id = int(form.get("id_procedimento", "0"))
                proc = self.server.store.get_processo(proc_id)
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                nup_destino = form.get("txtProcedimentoDestino", "").strip()
                destino = self.server.store.relacionar_processos(proc.id, nup_destino)
                if not destino:
                    relacionados = self.server.store.get_relacionados(proc.id)
                    self._send_html(
                        render_relacionamentos_processo(
                            proc,
                            relacionados,
                            error="Processo de destino não encontrado ou inválido.",
                        ),
                        status=400,
                    )
                    return
                self._redirect(
                    f"/sei/controlador.php?acao=procedimento_relacionar&id_procedimento={proc.id}&reload_arvore=1"
                )
                return

            if acao == "documento_gerar":
                proc_id = int(form.get("id_procedimento", "0"))
                proc = self.server.store.get_processo(proc_id)
                if not proc:
                    self._send_html("<h1>Processo não encontrado</h1>", status=404)
                    return
                tipo = form.get("tipo", "Despacho")
                descricao = form.get("txtDescricao", "").strip()
                conteudo = form.get("txaConteudo", "").strip()
                nivel_acesso = form.get("rdoNivelAcesso", "Público")
                hipotese_legal = form.get("selHipoteseLegal", "").strip()

                if nivel_acesso == "Restrito" and not hipotese_legal:
                    self._send_html(
                        render_documento_gerar(proc, tipo, error="Informe a Hipótese Legal para documento restrito."),
                        status=400,
                    )
                    return

                doc = self.server.store.create_documento(
                    processo_id=proc.id,
                    tipo=tipo,
                    descricao=descricao,
                    conteudo=conteudo,
                    nivel_acesso=nivel_acesso,
                    hipotese_legal=hipotese_legal,
                )
                assert doc is not None
                self._redirect(
                    f"/sei/controlador.php?acao=arvore_visualizar&id_procedimento={proc.id}"
                    f"&id_documento={doc.id}&reload_arvore=1"
                )
                return

            if acao == "editor_salvar":
                proc_id = int(form.get("id_procedimento", "0"))
                doc_id = int(form.get("id_documento", "0"))
                novo_conteudo = form.get("txaEditorConteudo", "")
                doc = self.server.store.update_documento_conteudo(proc_id, doc_id, novo_conteudo)
                if not doc:
                    self._send_html("<h1>Documento não encontrado ou não editável</h1>", status=404)
                    return
                self._redirect(
                    f"/sei/controlador.php?acao=arvore_visualizar&id_procedimento={proc_id}&id_documento={doc.id}"
                )
                return

        self._send_html("<h1>404 - Rota POST não encontrada</h1>", status=404)


class MockSeiServerRunner:
    """Gerencia o ciclo de vida do servidor mock em uma thread de fundo (ideal para fixtures pytest)."""

    def __init__(self, host: str = "127.0.0.1", port: int = 0) -> None:
        self.host = host
        self.port = port
        self._server: Optional[MockSeiHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def base_url(self) -> str:
        assert self._server is not None
        host, port = self._server.server_address
        return f"http://{host}:{port}"

    @property
    def store(self) -> MockSeiStore:
        assert self._server is not None
        return self._server.store

    def start(self) -> str:
        self._server = MockSeiHTTPServer((self.host, self.port))
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self.base_url

    def stop(self) -> None:
        if self._server:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa o servidor mock local do SEI 4.x.")
    parser.add_argument("--host", default="127.0.0.1", help="Endereço de bind (padrão: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="Porta HTTP (padrão: 8080)")
    args = parser.parse_args()

    server = MockSeiHTTPServer((args.host, args.port))
    print(f"Mock SEI rodando em http://{args.host}:{args.port}/sip/login.php")
    print("Credenciais padrão: usuário=teste | senha=teste123 | órgão=MGI")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando Mock SEI...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
