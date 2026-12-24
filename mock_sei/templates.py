"""Templates HTML simplificados que reproduzem os IDs e iframes do SEI 4.x."""

from __future__ import annotations

from html import escape
from urllib.parse import quote

from mock_sei.store import (
    DOCUMENT_TYPES,
    EXTERNAL_DOCUMENT_TYPES,
    HIPOTESES_LEGAIS,
    ORGAOS,
    PROCESS_TYPES,
    UNIDADES,
    Documento,
    Processo,
)

BASE_CSS = """
* { box-sizing: border-box; font-family: Arial, Helvetica, sans-serif; }
body { margin: 0; background: #f4f6f9; color: #222; font-size: 14px; }
.sei-topbar {
  background: #0d4b7a; color: #fff; height: 48px; padding: 0 16px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
}
.sei-brand { font-weight: bold; font-size: 18px; letter-spacing: 0.5px; }
.sei-topbar-right { display: flex; align-items: center; gap: 10px; }
.sei-topbar input, .sei-topbar select {
  padding: 5px 8px; border-radius: 3px; border: 1px solid #bcd0e0; font-size: 13px;
}
.sei-topbar a { color: #fff; text-decoration: none; font-size: 13px; }
.sei-layout { display: flex; min-height: calc(100vh - 48px); }
.sei-sidebar {
  width: 220px; background: #1c3550; color: #fff; padding: 12px 0; flex-shrink: 0;
}
.sei-sidebar ul { list-style: none; margin: 0; padding: 0; }
.sei-sidebar li a {
  display: block; padding: 10px 16px; color: #e6eef6; text-decoration: none;
  border-left: 3px solid transparent;
}
.sei-sidebar li a:hover, .sei-sidebar li a.active {
  background: #284b6e; border-left-color: #4db2ff; color: #fff;
}
.sei-main { flex: 1; padding: 20px; overflow: auto; }
.sei-card {
  background: #fff; border: 1px solid #d7dfe8; border-radius: 4px;
  padding: 18px; margin-bottom: 16px;
}
h1, h2, h3 { margin-top: 0; color: #0d4b7a; }
.infraBarraComandos { display: flex; gap: 8px; margin-bottom: 14px; flex-wrap: wrap; }
.infraButton {
  background: #0d4b7a; color: #fff; border: none; border-radius: 3px;
  padding: 7px 14px; cursor: pointer; font-size: 13px; text-decoration: none; display: inline-block;
}
.infraButton:hover { background: #0a3b61; }
.infraButtonSecondary { background: #5a6c7d; }
.infraField { margin-bottom: 12px; }
.infraField label { display: block; font-weight: bold; margin-bottom: 4px; font-size: 13px; }
.infraField input[type="text"], .infraField input[type="password"],
.infraField select, .infraField textarea {
  width: 100%; max-width: 560px; padding: 7px 9px; border: 1px solid #b5c2cf; border-radius: 3px;
}
.infraTable { width: 100%; border-collapse: collapse; margin-top: 8px; }
.infraTable th, .infraTable td {
  border: 1px solid #d7dfe8; padding: 8px 10px; text-align: left; font-size: 13px;
}
.infraTable th { background: #e9f0f7; color: #0d4b7a; }
.infraAlertError {
  background: #fdecea; color: #8a1f17; border: 1px solid #f5c2c0;
  padding: 10px 12px; border-radius: 4px; margin-bottom: 12px;
}
.infraAlertSuccess {
  background: #e8f5e9; color: #1b5e20; border: 1px solid #b9dfc0;
  padding: 10px 12px; border-radius: 4px; margin-bottom: 12px;
}
.sei-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.sei-workspace {
  display: flex; height: calc(100vh - 48px); width: 100%;
}
#ifrArvore {
  width: 320px; height: 100%; border: none; border-right: 1px solid #c5d1dc; background: #fff;
}
#ifrVisualizacao {
  flex: 1; height: 100%; border: none; background: #f8fafc;
}
.ancoraOpcao {
  display: block; padding: 7px 10px; color: #0d4b7a; text-decoration: none;
  border-bottom: 1px solid #eef2f6;
}
.ancoraOpcao:hover { background: #edf4fb; }
.badge {
  display: inline-block; padding: 2px 7px; border-radius: 10px; font-size: 11px; font-weight: bold;
}
.badge-publico { background: #e3f2fd; color: #0d47a1; }
.badge-restrito { background: #fff3e0; color: #e65100; }
.badge-sigiloso { background: #ffebee; color: #b71c1c; }

@media (max-width: 768px) {
  .sei-topbar { height: auto; flex-wrap: wrap; padding: 10px 12px; gap: 8px; }
  .sei-topbar-right { width: 100%; flex-wrap: wrap; gap: 6px; }
  #frmPesquisaRapida { flex: 1 1 100%; }
  #txtPesquisaRapida { flex: 1; min-width: 0; }
  .sei-layout { flex-direction: column; }
  .sei-sidebar { width: 100%; padding: 6px 8px; }
  .sei-sidebar ul { display: flex; gap: 6px; overflow-x: auto; }
  .sei-sidebar li a { padding: 7px 10px; border-left: none; border-bottom: 3px solid transparent; white-space: nowrap; }
  .sei-sidebar li a:hover, .sei-sidebar li a.active { border-left: none; border-bottom-color: #4db2ff; }
  .sei-main { padding: 12px; }
  .sei-grid-2 { grid-template-columns: 1fr; }
  .infraTable { display: block; overflow-x: auto; }
  .sei-workspace { flex-direction: column; height: auto; min-height: calc(100vh - 90px); }
  #ifrArvore { width: 100%; height: 220px; border-right: none; border-bottom: 2px solid #c5d1dc; }
  #ifrVisualizacao { width: 100%; min-height: 520px; }
}
"""


def _render_shell(title: str, session: dict[str, str], active: str, content: str) -> str:
    unidade_opts = "".join(
        f'<option value="{escape(u)}"{" selected" if u == session["unidade"] else ""}>{escape(u)}</option>'
        for u in UNIDADES
    )
    menu_items = [
        ("controle", "Controle de Processos", "/sei/controlador.php?acao=procedimento_controlar"),
        ("iniciar", "Iniciar Processo", "/sei/controlador.php?acao=procedimento_escolher_tipo"),
        ("pesquisa", "Pesquisa", "/sei/controlador.php?acao=protocolo_pesquisar"),
    ]
    menu_html = "".join(
        f'<li><a href="{href}" class="{"active" if key == active else ""}">{escape(label)}</a></li>'
        for key, label, href in menu_items
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SEI - {escape(title)}</title>
  <style>{BASE_CSS}</style>
</head>
<body>
  <header class="sei-topbar">
    <div class="sei-brand">SEI! Mock 4.x</div>
    <div class="sei-topbar-right">
      <form id="frmPesquisaRapida" method="get" action="/sei/controlador.php" style="margin:0;display:flex;gap:4px;">
        <input type="hidden" name="acao" value="protocolo_pesquisar" />
        <input type="hidden" name="rapida" value="1" />
        <input id="txtPesquisaRapida" name="q" type="text" placeholder="Pesquisar..." aria-label="Pesquisa Rápida" />
        <button id="btnPesquisaRapida" type="submit" class="infraButton">Ir</button>
      </form>
      <form id="frmUnidade" method="post" action="/sei/controlador.php?acao=trocar_unidade" style="margin:0;">
        <select id="selInfraUnidades" name="selInfraUnidades" onchange="this.form.submit()" aria-label="Unidade">
          {unidade_opts}
        </select>
      </form>
      <span id="spnUsuarioLogado">{escape(session["usuario"])}/{escape(session["orgao"])}</span>
      <a id="lnkInfraSairSistema" href="/sei/controlador.php?acao=sair" title="Sair do Sistema">Sair</a>
    </div>
  </header>
  <div class="sei-layout">
    <nav id="main-menu" class="sei-sidebar" aria-label="Menu Principal">
      <ul>{menu_html}</ul>
    </nav>
    <main class="sei-main">{content}</main>
  </div>
</body>
</html>"""


def render_login(error: str = "", usuario: str = "", orgao: str = "MGI") -> str:
    orgao_opts = "".join(
        f'<option value="{escape(o)}"{" selected" if o == orgao else ""}>{escape(o)}</option>'
        for o in ORGAOS
    )
    alert_html = f'<div id="divInfraExcecao" class="infraAlertError" role="alert">{escape(error)}</div>' if error else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SEI - Acesso ao Sistema</title>
  <style>
    {BASE_CSS}
    .login-wrapper {{ max-width: 420px; margin: 70px auto; }}
  </style>
</head>
<body>
  <header class="sei-topbar"><div class="sei-brand">SEI! — Sistema Eletrônico de Informações (Mock)</div></header>
  <div class="login-wrapper">
    <div class="sei-card">
      <h2>Acesso ao SEI</h2>
      {alert_html}
      <form id="frmLogin" method="post" action="/sip/login.php">
        <div class="infraField">
          <label for="txtUsuario">Usuário</label>
          <input id="txtUsuario" name="txtUsuario" type="text" value="{escape(usuario)}" autocomplete="username" required />
        </div>
        <div class="infraField">
          <label for="pwdSenha">Senha</label>
          <input id="pwdSenha" name="pwdSenha" type="password" autocomplete="current-password" required />
        </div>
        <div class="infraField">
          <label for="selOrgao">Órgão</label>
          <select id="selOrgao" name="selOrgao">{orgao_opts}</select>
        </div>
        <button id="Acessar" name="sbmAcessar" type="submit" class="infraButton">Acessar</button>
      </form>
    </div>
  </div>
</body>
</html>"""


def _processo_row(p: Processo) -> str:
    badge_cls = f"badge-{p.nivel_acesso.lower().replace('ú', 'u')}"
    return (
        f"<tr>"
        f'<td><a class="processoVisualizado" href="/sei/controlador.php?acao=procedimento_trabalhar&id_procedimento={p.id}">'
        f"{escape(p.nup)}</a></td>"
        f"<td>{escape(p.tipo)}</td>"
        f"<td>{escape(p.especificacao)}</td>"
        f'<td><span class="badge {badge_cls}">{escape(p.nivel_acesso)}</span></td>'
        f"</tr>"
    )


def render_controle_processos(session: dict[str, str], processos: list[Processo]) -> str:
    recebidos = [p for p in processos if p.origem == "recebido"]
    gerados = [p for p in processos if p.origem == "gerado"]
    rec_rows = "".join(_processo_row(p) for p in recebidos) or '<tr><td colspan="4">Nenhum processo recebido.</td></tr>'
    ger_rows = "".join(_processo_row(p) for p in gerados) or '<tr><td colspan="4">Nenhum processo gerado.</td></tr>'
    content = f"""
    <div class="sei-card">
      <h1>Controle de Processos</h1>
      <div class="infraBarraComandos">
        <a id="lnkIniciarProcesso" class="infraButton" href="/sei/controlador.php?acao=procedimento_escolher_tipo">Iniciar Processo</a>
      </div>
      <div class="sei-grid-2">
        <div>
          <h3>Recebidos ({len(recebidos)})</h3>
          <table id="tblProcessosRecebidos" class="infraTable">
            <thead><tr><th>Processo</th><th>Tipo</th><th>Especificação</th><th>Acesso</th></tr></thead>
            <tbody>{rec_rows}</tbody>
          </table>
        </div>
        <div>
          <h3>Gerados ({len(gerados)})</h3>
          <table id="tblProcessosGerados" class="infraTable">
            <thead><tr><th>Processo</th><th>Tipo</th><th>Especificação</th><th>Acesso</th></tr></thead>
            <tbody>{ger_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    """
    return _render_shell("Controle de Processos", session, "controle", content)


def render_escolher_tipo_processo(session: dict[str, str]) -> str:
    items = "".join(
        f'<tr><td><a class="ancoraOpcao" href="/sei/controlador.php?acao=procedimento_gerar&tipo={quote(t)}">{escape(t)}</a></td></tr>'
        for t in PROCESS_TYPES
    )
    content = f"""
    <div class="sei-card">
      <h1>Iniciar Processo — Escolha o Tipo do Processo</h1>
      <div class="infraField">
        <label for="txtFiltro">Filtrar tipo de processo</label>
        <input id="txtFiltro" type="text" placeholder="Digite para filtrar..." oninput="filtrarTipos(this.value)" />
      </div>
      <table id="tblTipoProcedimento" class="infraTable">
        <tbody>{items}</tbody>
      </table>
    </div>
    <script>
      function filtrarTipos(termo) {{
        var q = termo.toLowerCase();
        document.querySelectorAll('#tblTipoProcedimento tbody tr').forEach(function(tr) {{
          tr.style.display = tr.textContent.toLowerCase().includes(q) ? '' : 'none';
        }});
      }}
    </script>
    """
    return _render_shell("Iniciar Processo", session, "iniciar", content)


def render_gerar_processo(session: dict[str, str], tipo: str, error: str = "") -> str:
    hip_opts = '<option value="">Selecione...</option>' + "".join(
        f'<option value="{escape(h)}">{escape(h)}</option>' for h in HIPOTESES_LEGAIS
    )
    alert_html = f'<div id="divInfraExcecao" class="infraAlertError" role="alert">{escape(error)}</div>' if error else ""
    content = f"""
    <div class="sei-card">
      <h1>Iniciar Processo</h1>
      {alert_html}
      <form id="frmProcedimentoCadastro" method="post" action="/sei/controlador.php?acao=procedimento_gerar">
        <div class="infraField">
          <label for="txtTipoProcedimento">Tipo do Processo</label>
          <input id="txtTipoProcedimento" name="tipo" type="text" value="{escape(tipo)}" readonly />
        </div>
        <div class="infraField">
          <label for="txtDescricao">Especificação</label>
          <input id="txtDescricao" name="txtDescricao" type="text" required />
        </div>
        <div class="infraField">
          <label for="txtInteressadoProcedimento">Interessados</label>
          <input id="txtInteressadoProcedimento" name="txtInteressadoProcedimento" type="text" />
        </div>
        <div class="infraField">
          <label for="txaObservacoes">Observações desta unidade</label>
          <textarea id="txaObservacoes" name="txaObservacoes" rows="3"></textarea>
        </div>
        <fieldset class="infraField" style="border:1px solid #d7dfe8;padding:10px;max-width:560px;">
          <legend><strong>Nível de Acesso</strong></legend>
          <label style="display:inline-block;margin-right:16px;font-weight:normal;">
            <input id="optPublico" type="radio" name="rdoNivelAcesso" value="Público" checked onchange="toggleHipotese()" /> Público
          </label>
          <label style="display:inline-block;margin-right:16px;font-weight:normal;">
            <input id="optRestrito" type="radio" name="rdoNivelAcesso" value="Restrito" onchange="toggleHipotese()" /> Restrito
          </label>
          <label style="display:inline-block;font-weight:normal;">
            <input id="optSigiloso" type="radio" name="rdoNivelAcesso" value="Sigiloso" onchange="toggleHipotese()" /> Sigiloso
          </label>
        </fieldset>
        <div id="divHipoteseLegal" class="infraField" style="display:none;">
          <label for="selHipoteseLegal">Hipótese Legal</label>
          <select id="selHipoteseLegal" name="selHipoteseLegal">{hip_opts}</select>
        </div>
        <div class="infraBarraComandos">
          <button id="btnSalvar" type="submit" class="infraButton">Salvar</button>
          <a class="infraButton infraButtonSecondary" href="/sei/controlador.php?acao=procedimento_controlar">Cancelar</a>
        </div>
      </form>
    </div>
    <script>
      function toggleHipotese() {{
        var restrito = document.getElementById('optRestrito').checked || document.getElementById('optSigiloso').checked;
        document.getElementById('divHipoteseLegal').style.display = restrito ? 'block' : 'none';
      }}
    </script>
    """
    return _render_shell("Iniciar Processo", session, "iniciar", content)


def render_processo_trabalhar(session: dict[str, str], processo: Processo) -> str:
    unidade_opts = "".join(
        f'<option value="{escape(u)}"{" selected" if u == session["unidade"] else ""}>{escape(u)}</option>'
        for u in UNIDADES
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SEI - Processo {escape(processo.nup)}</title>
  <style>{BASE_CSS}</style>
</head>
<body>
  <header class="sei-topbar">
    <div style="display:flex;align-items:center;gap:14px;">
      <div class="sei-brand">SEI! Mock 4.x</div>
      <a id="lnkControleProcessos" href="/sei/controlador.php?acao=procedimento_controlar">← Controle de Processos</a>
    </div>
    <div class="sei-topbar-right">
      <form id="frmPesquisaRapida" method="get" action="/sei/controlador.php" style="margin:0;display:flex;gap:4px;">
        <input type="hidden" name="acao" value="protocolo_pesquisar" />
        <input type="hidden" name="rapida" value="1" />
        <input id="txtPesquisaRapida" name="q" type="text" placeholder="Pesquisar..." aria-label="Pesquisa Rápida" />
        <button id="btnPesquisaRapida" type="submit" class="infraButton">Ir</button>
      </form>
      <select id="selInfraUnidades" aria-label="Unidade">{unidade_opts}</select>
      <span id="spnUsuarioLogado">{escape(session["usuario"])}/{escape(session["orgao"])}</span>
      <a id="lnkInfraSairSistema" href="/sei/controlador.php?acao=sair">Sair</a>
    </div>
  </header>
  <div class="sei-workspace">
    <iframe id="ifrArvore" name="ifrArvore" src="/sei/controlador.php?acao=procedimento_visualizar&id_procedimento={processo.id}"></iframe>
    <iframe id="ifrVisualizacao" name="ifrVisualizacao" src="/sei/controlador.php?acao=arvore_visualizar&id_procedimento={processo.id}"></iframe>
  </div>
</body>
</html>"""


def render_arvore(processo: Processo, relacionados: list[Processo]) -> str:
    docs_html = "".join(
        f'<li style="margin:6px 0;">'
        f'<a class="infraArvoreNo" data-numero-sei="{escape(d.numero_sei)}" data-externo="{"true" if d.externo else "false"}" '
        f'target="ifrVisualizacao" '
        f'href="/sei/controlador.php?acao=arvore_visualizar&id_procedimento={processo.id}&id_documento={d.id}">'
        f'{"📎" if d.externo else "📄"} {escape(d.label_arvore())}'
        f"</a></li>"
        for d in processo.documentos
    )
    rel_html = ""
    if relacionados:
        rel_items = "".join(
            f'<li style="margin:5px 0;">'
            f'<a class="ancoraRelacionamento" target="_top" data-tipo="{escape(r.tipo)}" '
            f'href="/sei/controlador.php?acao=procedimento_trabalhar&id_procedimento={r.id}">'
            f"🔗 {escape(r.nup)}</a>"
            f'<div class="rel-tipo" style="font-size:11px;color:#555;padding-left:18px;">{escape(r.tipo)}</div>'
            f"</li>"
            for r in relacionados
        )
        rel_html = f"""
        <hr style="border:none;border-top:1px solid #d7dfe8;margin:14px 0;" />
        <div id="divRelacionamentos">
          <div style="font-weight:bold;color:#0d4b7a;font-size:12px;margin-bottom:6px;">Processos Relacionados</div>
          <ul id="ulProcessosRelacionados" class="arvore-lista">{rel_items}</ul>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
  <style>
    {BASE_CSS}
    body {{ background: #fff; padding: 12px; }}
    .infraArvoreNo, .ancoraRelacionamento {{ color: #0d4b7a; text-decoration: none; font-size: 13px; }}
    .infraArvoreNo:hover, .ancoraRelacionamento:hover {{ text-decoration: underline; }}
    .infraArvoreRaiz {{ font-weight: bold; display: block; margin-bottom: 10px; }}
    ul.arvore-lista {{ list-style: none; padding-left: 12px; margin: 0; }}
  </style>
</head>
<body>
  <div id="divArvore">
    <a id="lnkProcessoRaiz" class="infraArvoreNo infraArvoreRaiz" target="ifrVisualizacao"
       href="/sei/controlador.php?acao=arvore_visualizar&id_procedimento={processo.id}">
       📁 {escape(processo.nup)}
    </a>
    <ul id="ulDocumentosArvore" class="arvore-lista">{docs_html}</ul>
    {rel_html}
  </div>
</body>
</html>"""


def render_visualizacao_processo(
    processo: Processo,
    documento: Documento | None = None,
    reload_arvore: bool = False,
) -> str:
    reload_script = ""
    if reload_arvore:
        reload_script = """
        <script>
          if (window.parent && window.parent.document.getElementById('ifrArvore')) {
            window.parent.document.getElementById('ifrArvore').contentWindow.location.reload();
          }
        </script>
        """

    doc_actions = ""
    if documento is not None:
        if not documento.externo:
            doc_actions += (
                f'<a class="infraButton" title="Editar Conteúdo" '
                f'href="/sei/controlador.php?acao=editor_montar&id_procedimento={processo.id}&id_documento={documento.id}">'
                f"Editar Conteúdo</a>"
            )
        doc_actions += (
            f'<a class="infraButton infraButtonSecondary" title="Baixar Documento" '
            f'href="/sei/controlador.php?acao=documento_download_anexo&id_procedimento={processo.id}&id_documento={documento.id}">'
            f"Baixar Documento</a>"
        )

    toolbar = f"""
    <div id="divArvoreAcoes" class="infraBarraComandos">
      <a class="infraButton" title="Incluir Documento"
         href="/sei/controlador.php?acao=documento_escolher_tipo&id_procedimento={processo.id}">
         Incluir Documento
      </a>
      <a class="infraButton infraButtonSecondary" title="Consultar/Alterar Processo"
         href="/sei/controlador.php?acao=procedimento_consultar&id_procedimento={processo.id}">
         Consultar/Alterar Processo
      </a>
      <a class="infraButton infraButtonSecondary" title="Relacionamentos do Processo"
         href="/sei/controlador.php?acao=procedimento_relacionar&id_procedimento={processo.id}">
         Relacionamentos do Processo
      </a>
      {doc_actions}
    </div>
    """

    if documento is not None:
        badge_cls = f"badge-{documento.nivel_acesso.lower().replace('ú', 'u')}"
        externo_info = ""
        if documento.externo:
            externo_info = (
                f'<p><strong>Origem:</strong> <span id="spnOrigemDocumento">Externo</span></p>'
                f'<p><strong>Formato:</strong> <span id="spnFormatoDocumento">{escape(documento.formato)}</span></p>'
                f'<p><strong>Arquivo Anexo:</strong> <span id="spnNomeArquivo">{escape(documento.arquivo_nome)}</span></p>'
            )
        else:
            externo_info = '<p><strong>Origem:</strong> <span id="spnOrigemDocumento">Interno</span></p>'

        body = f"""
        <div class="sei-card" id="divDocumentoVisualizacao">
          <h2><span id="spnTipoDocumento">{escape(documento.tipo)}</span> nº <span id="spnNumeroSei">{escape(documento.numero_sei)}</span></h2>
          <p><strong>Processo:</strong> <span id="spnNupDocumento">{escape(processo.nup)}</span></p>
          <p><strong>Descrição:</strong> <span id="spnDescricaoDocumento">{escape(documento.descricao)}</span></p>
          <p><strong>Data do Documento:</strong> <span id="spnDataDocumento">{escape(documento.data_documento)}</span></p>
          {externo_info}
          <p><strong>Nível de Acesso:</strong> <span id="spnNivelAcessoDocumento" class="badge {badge_cls}">{escape(documento.nivel_acesso)}</span></p>
          {"<p><strong>Hipótese Legal:</strong> <span id='spnHipoteseLegalDocumento'>" + escape(documento.hipotese_legal) + "</span></p>" if documento.hipotese_legal else ""}
          <hr />
          <div id="divConteudoDocumento" style="white-space:pre-wrap;padding:8px 0;">{escape(documento.conteudo)}</div>
        </div>
        """
    else:
        badge_cls = f"badge-{processo.nivel_acesso.lower().replace('ú', 'u')}"
        body = f"""
        <div class="sei-card" id="divDadosProcesso">
          <h2>Processo <span id="spnNupProcesso">{escape(processo.nup)}</span></h2>
          <p><strong>Tipo:</strong> <span id="spnTipoProcesso">{escape(processo.tipo)}</span></p>
          <p><strong>Data de Autuação:</strong> <span id="spnDataAutuacao">{escape(processo.data_autuacao)}</span></p>
          <p><strong>Especificação:</strong> <span id="spnEspecificacao">{escape(processo.especificacao)}</span></p>
          <p><strong>Interessado:</strong> <span id="spnInteressado">{escape(processo.interessado or '—')}</span></p>
          <p><strong>Unidade Geradora:</strong> <span id="spnUnidadeGeradora">{escape(processo.unidade)}</span></p>
          <p><strong>Nível de Acesso:</strong> <span id="spnNivelAcesso" class="badge {badge_cls}">{escape(processo.nivel_acesso)}</span></p>
          {"<p><strong>Hipótese Legal:</strong> <span id='spnHipoteseLegal'>" + escape(processo.hipotese_legal) + "</span></p>" if processo.hipotese_legal else ""}
          <p><strong>Observações:</strong> <span id="spnObservacoes">{escape(processo.observacoes or '—')}</span></p>
          <p><strong>Total de Documentos:</strong> <span id="spnTotalDocumentos">{len(processo.documentos)}</span></p>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /><style>{BASE_CSS} body {{ padding: 16px; background: #f8fafc; }}</style></head>
<body>
  {toolbar}
  {body}
  {reload_script}
</body>
</html>"""


def render_consultar_processo(processo: Processo) -> str:
    """Tela 'Consultar/Alterar Processo' (atributos completos do processo)."""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /><style>{BASE_CSS} body {{ padding: 16px; background: #f8fafc; }}</style></head>
<body>
  <div class="sei-card" id="divConsultaProcesso">
    <h2>Consultar Processo</h2>
    <div class="infraField">
      <label for="txtProtocolo">Protocolo (NUP)</label>
      <input id="txtProtocolo" type="text" value="{escape(processo.nup)}" readonly />
    </div>
    <div class="infraField">
      <label for="txtDataAutuacao">Data de Autuação</label>
      <input id="txtDataAutuacao" type="text" value="{escape(processo.data_autuacao)}" readonly />
    </div>
    <div class="infraField">
      <label for="txtTipoProcedimento">Tipo do Processo</label>
      <input id="txtTipoProcedimento" type="text" value="{escape(processo.tipo)}" readonly />
    </div>
    <div class="infraField">
      <label for="txtDescricao">Especificação</label>
      <input id="txtDescricao" type="text" value="{escape(processo.especificacao)}" readonly />
    </div>
    <div class="infraField">
      <label for="txtInteressadoProcedimento">Interessados</label>
      <input id="txtInteressadoProcedimento" type="text" value="{escape(processo.interessado)}" readonly />
    </div>
    <div class="infraField">
      <label for="txtUnidadeGeradora">Unidade Geradora</label>
      <input id="txtUnidadeGeradora" type="text" value="{escape(processo.unidade)}" readonly />
    </div>
    <div class="infraField">
      <label for="txtNivelAcesso">Nível de Acesso</label>
      <input id="txtNivelAcesso" type="text" value="{escape(processo.nivel_acesso)}" readonly />
    </div>
    <div class="infraField">
      <label for="txtHipoteseLegal">Hipótese Legal</label>
      <input id="txtHipoteseLegal" type="text" value="{escape(processo.hipotese_legal)}" readonly />
    </div>
    <div class="infraField">
      <label for="txaObservacoes">Observações desta unidade</label>
      <textarea id="txaObservacoes" rows="3" readonly>{escape(processo.observacoes)}</textarea>
    </div>
    <div class="infraBarraComandos">
      <a class="infraButton infraButtonSecondary" href="/sei/controlador.php?acao=arvore_visualizar&id_procedimento={processo.id}">Fechar</a>
    </div>
  </div>
</body>
</html>"""


def render_relacionamentos_processo(
    processo: Processo,
    relacionados: list[Processo],
    error: str = "",
    reload_arvore: bool = False,
) -> str:
    reload_script = ""
    if reload_arvore:
        reload_script = """
        <script>
          if (window.parent && window.parent.document.getElementById('ifrArvore')) {
            window.parent.document.getElementById('ifrArvore').contentWindow.location.reload();
          }
        </script>
        """
    alert_html = f'<div id="divInfraExcecao" class="infraAlertError" role="alert">{escape(error)}</div>' if error else ""
    rows = "".join(
        f"<tr>"
        f'<td><a target="_top" href="/sei/controlador.php?acao=procedimento_trabalhar&id_procedimento={r.id}">{escape(r.nup)}</a></td>'
        f"<td>{escape(r.tipo)}</td>"
        f"<td>{escape(r.especificacao)}</td>"
        f"<td>{escape(r.data_autuacao)}</td>"
        f"</tr>"
        for r in relacionados
    ) or '<tr><td colspan="4">Nenhum processo relacionado.</td></tr>'

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /><style>{BASE_CSS} body {{ padding: 16px; background: #f8fafc; }}</style></head>
<body>
  <div class="sei-card" id="divRelacionamentosProcesso">
    <h2>Relacionamentos do Processo {escape(processo.nup)}</h2>
    {alert_html}
    <form id="frmProcedimentoRelacionar" method="post" action="/sei/controlador.php?acao=procedimento_relacionar">
      <input type="hidden" name="id_procedimento" value="{processo.id}" />
      <div class="infraField">
        <label for="txtProcedimentoDestino">Protocolo do Processo Relacionado (NUP)</label>
        <input id="txtProcedimentoDestino" name="txtProcedimentoDestino" type="text" placeholder="Ex: 00001.000002/2026-45" required />
      </div>
      <div class="infraBarraComandos">
        <button id="btnAdicionarRelacionamento" type="submit" class="infraButton">Adicionar</button>
        <a class="infraButton infraButtonSecondary" href="/sei/controlador.php?acao=arvore_visualizar&id_procedimento={processo.id}">Voltar</a>
      </div>
    </form>
    <h3>Lista de Processos Relacionados (<span id="spnQtdRelacionados">{len(relacionados)}</span>)</h3>
    <table id="tblProcessosRelacionados" class="infraTable">
      <thead><tr><th>Processo</th><th>Tipo</th><th>Especificação</th><th>Autuação</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
  {reload_script}
</body>
</html>"""


def render_documento_escolher_tipo(processo: Processo) -> str:
    rows = []
    for t in DOCUMENT_TYPES:
        if t == "Externo":
            href = f"/sei/controlador.php?acao=documento_receber&id_procedimento={processo.id}"
        else:
            href = f"/sei/controlador.php?acao=documento_gerar&id_procedimento={processo.id}&tipo={quote(t)}"
        rows.append(f'<tr><td><a class="ancoraOpcao" href="{href}">{escape(t)}</a></td></tr>')
    items = "".join(rows)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /><style>{BASE_CSS} body {{ padding: 16px; background: #f8fafc; }}</style></head>
<body>
  <div class="sei-card">
    <h2>Incluir Documento — Escolha o Tipo do Documento</h2>
    <div class="infraField">
      <label for="txtFiltro">Filtrar tipo de documento</label>
      <input id="txtFiltro" type="text" placeholder="Digite para filtrar..." oninput="filtrar(this.value)" />
    </div>
    <table id="tblTipoDocumento" class="infraTable">
      <tbody>{items}</tbody>
    </table>
  </div>
  <script>
    function filtrar(termo) {{
      var q = termo.toLowerCase();
      document.querySelectorAll('#tblTipoDocumento tbody tr').forEach(function(tr) {{
        tr.style.display = tr.textContent.toLowerCase().includes(q) ? '' : 'none';
      }});
    }}
  </script>
</body>
</html>"""


def render_documento_gerar(processo: Processo, tipo: str, error: str = "") -> str:
    hip_opts = '<option value="">Selecione...</option>' + "".join(
        f'<option value="{escape(h)}">{escape(h)}</option>' for h in HIPOTESES_LEGAIS
    )
    alert_html = f'<div id="divInfraExcecao" class="infraAlertError" role="alert">{escape(error)}</div>' if error else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /><style>{BASE_CSS} body {{ padding: 16px; background: #f8fafc; }}</style></head>
<body>
  <div class="sei-card">
    <h2>Gerar Documento — {escape(tipo)}</h2>
    {alert_html}
    <form id="frmDocumentoCadastro" method="post" action="/sei/controlador.php?acao=documento_gerar">
      <input type="hidden" name="id_procedimento" value="{processo.id}" />
      <input type="hidden" name="tipo" value="{escape(tipo)}" />
      <div class="infraField">
        <label for="txtDescricao">Descrição</label>
        <input id="txtDescricao" name="txtDescricao" type="text" required />
      </div>
      <div class="infraField">
        <label for="txaConteudo">Conteúdo do Documento</label>
        <textarea id="txaConteudo" name="txaConteudo" rows="5"></textarea>
      </div>
      <fieldset class="infraField" style="border:1px solid #d7dfe8;padding:10px;max-width:560px;">
        <legend><strong>Nível de Acesso</strong></legend>
        <label style="display:inline-block;margin-right:16px;font-weight:normal;">
          <input id="optPublico" type="radio" name="rdoNivelAcesso" value="Público" checked onchange="toggleHip()" /> Público
        </label>
        <label style="display:inline-block;font-weight:normal;">
          <input id="optRestrito" type="radio" name="rdoNivelAcesso" value="Restrito" onchange="toggleHip()" /> Restrito
        </label>
      </fieldset>
      <div id="divHipoteseLegal" class="infraField" style="display:none;">
        <label for="selHipoteseLegal">Hipótese Legal</label>
        <select id="selHipoteseLegal" name="selHipoteseLegal">{hip_opts}</select>
      </div>
      <div class="infraBarraComandos">
        <button id="btnSalvar" type="submit" class="infraButton">Confirmar Dados</button>
      </div>
    </form>
  </div>
  <script>
    function toggleHip() {{
      document.getElementById('divHipoteseLegal').style.display =
        document.getElementById('optRestrito').checked ? 'block' : 'none';
    }}
  </script>
</body>
</html>"""


def render_documento_externo(processo: Processo, error: str = "") -> str:
    """Tela 'Registrar Documento Externo' (`acao=documento_receber`)."""
    serie_opts = '<option value="">Selecione...</option>' + "".join(
        f'<option value="{escape(t)}">{escape(t)}</option>' for t in EXTERNAL_DOCUMENT_TYPES
    )
    hip_opts = '<option value="">Selecione...</option>' + "".join(
        f'<option value="{escape(h)}">{escape(h)}</option>' for h in HIPOTESES_LEGAIS
    )
    alert_html = f'<div id="divInfraExcecao" class="infraAlertError" role="alert">{escape(error)}</div>' if error else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /><style>{BASE_CSS} body {{ padding: 16px; background: #f8fafc; }}</style></head>
<body>
  <div class="sei-card">
    <h2>Registrar Documento Externo</h2>
    {alert_html}
    <form id="frmDocumentoExterno" method="post" enctype="multipart/form-data"
          action="/sei/controlador.php?acao=documento_receber">
      <input type="hidden" name="id_procedimento" value="{processo.id}" />
      <div class="infraField">
        <label for="selSerie">Tipo do Documento</label>
        <select id="selSerie" name="selSerie" required>{serie_opts}</select>
      </div>
      <div class="infraField">
        <label for="txtDataElaboracao">Data do Documento</label>
        <input id="txtDataElaboracao" name="txtDataElaboracao" type="text" placeholder="DD/MM/AAAA" required />
      </div>
      <div class="infraField">
        <label for="txtNumero">Número / Nome na Árvore</label>
        <input id="txtNumero" name="txtNumero" type="text" placeholder="Ex: NF 1234" />
      </div>
      <fieldset class="infraField" style="border:1px solid #d7dfe8;padding:10px;max-width:560px;">
        <legend><strong>Formato</strong></legend>
        <label style="display:inline-block;margin-right:16px;font-weight:normal;">
          <input id="optNato" type="radio" name="rdoFormato" value="Nato-digital" checked /> Nato-digital
        </label>
        <label style="display:inline-block;font-weight:normal;">
          <input id="optDigitalizado" type="radio" name="rdoFormato" value="Digitalizado nesta Unidade" /> Digitalizado nesta Unidade
        </label>
      </fieldset>
      <div class="infraField">
        <label for="filArquivo">Anexar Arquivo</label>
        <input id="filArquivo" name="filArquivo" type="file" required />
      </div>
      <fieldset class="infraField" style="border:1px solid #d7dfe8;padding:10px;max-width:560px;">
        <legend><strong>Nível de Acesso</strong></legend>
        <label style="display:inline-block;margin-right:16px;font-weight:normal;">
          <input id="optPublico" type="radio" name="rdoNivelAcesso" value="Público" checked onchange="toggleHip()" /> Público
        </label>
        <label style="display:inline-block;font-weight:normal;">
          <input id="optRestrito" type="radio" name="rdoNivelAcesso" value="Restrito" onchange="toggleHip()" /> Restrito
        </label>
      </fieldset>
      <div id="divHipoteseLegal" class="infraField" style="display:none;">
        <label for="selHipoteseLegal">Hipótese Legal</label>
        <select id="selHipoteseLegal" name="selHipoteseLegal">{hip_opts}</select>
      </div>
      <div class="infraBarraComandos">
        <button id="btnSalvar" type="submit" class="infraButton">Confirmar Dados</button>
      </div>
    </form>
  </div>
  <script>
    function toggleHip() {{
      document.getElementById('divHipoteseLegal').style.display =
        document.getElementById('optRestrito').checked ? 'block' : 'none';
    }}
  </script>
</body>
</html>"""


def render_editor_documento(processo: Processo, documento: Documento) -> str:
    """Tela simplificada do Editor de Conteúdo do SEI (`acao=editor_montar`)."""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /><style>{BASE_CSS} body {{ padding: 16px; background: #f8fafc; }}</style></head>
<body>
  <div class="sei-card" id="divEditorDocumento">
    <h2>Editar Conteúdo — {escape(documento.tipo)} nº {escape(documento.numero_sei)}</h2>
    <form id="frmEditorDocumento" method="post" action="/sei/controlador.php?acao=editor_salvar">
      <input type="hidden" name="id_procedimento" value="{processo.id}" />
      <input type="hidden" name="id_documento" value="{documento.id}" />
      <div class="infraField">
        <label for="txaEditorConteudo">Texto do Documento</label>
        <textarea id="txaEditorConteudo" name="txaEditorConteudo" rows="10">{escape(documento.conteudo)}</textarea>
      </div>
      <div class="infraBarraComandos">
        <button id="btnSalvarEditor" type="submit" class="infraButton">Salvar</button>
        <a class="infraButton infraButtonSecondary"
           href="/sei/controlador.php?acao=arvore_visualizar&id_procedimento={processo.id}&id_documento={documento.id}">Cancelar</a>
      </div>
    </form>
  </div>
</body>
</html>"""


def render_pesquisa(
    session: dict[str, str],
    query: str,
    tipo_selecionado: str,
    resultados: list[Processo],
) -> str:
    tipo_opts = '<option value="">Todos</option>' + "".join(
        f'<option value="{escape(t)}"{" selected" if t == tipo_selecionado else ""}>{escape(t)}</option>'
        for t in PROCESS_TYPES
    )
    rows = "".join(_processo_row(p) for p in resultados) or '<tr><td colspan="4">Nenhum registro encontrado.</td></tr>'
    content = f"""
    <div class="sei-card">
      <h1>Pesquisa de Processos</h1>
      <form id="frmPesquisaProtocolo" method="get" action="/sei/controlador.php">
        <input type="hidden" name="acao" value="protocolo_pesquisar" />
        <div class="infraField">
          <label for="txtPesquisa">Texto para Pesquisa</label>
          <input id="txtPesquisa" name="q" type="text" value="{escape(query)}" placeholder="NUP, especificação, interessado ou documento" />
        </div>
        <div class="infraField">
          <label for="selTipoProcedimentoPesquisa">Tipo do Processo</label>
          <select id="selTipoProcedimentoPesquisa" name="tipo">{tipo_opts}</select>
        </div>
        <div class="infraBarraComandos">
          <button id="sbmPesquisar" type="submit" class="infraButton">Pesquisar</button>
        </div>
      </form>
      <h3>Resultados (<span id="spnQtdResultados">{len(resultados)}</span>)</h3>
      <table id="tblResultadoPesquisa" class="infraTable">
        <thead><tr><th>Processo</th><th>Tipo</th><th>Especificação</th><th>Acesso</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    """
    return _render_shell("Pesquisa", session, "pesquisa", content)
