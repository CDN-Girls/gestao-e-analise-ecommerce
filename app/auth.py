""""Autenticação local e perfis para a aplicação Olist."""
import base64
import hashlib
from pathlib import Path
import hmac
import time

import streamlit as st

PERFIS = {"admin": "Administrador", "visitante": "Visitante"}


def _contas():
    try:
        cfg = st.secrets.get("auth", {})
        return [cfg.get("admin", {}), cfg.get("visitante", {})]
    except Exception:
        return []


def _conferir(senha, valor_salvo):
    try:
        algoritmo, repeticoes, sal, digest = valor_salvo.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        esperado = bytes.fromhex(digest)
        calculado = hashlib.pbkdf2_hmac(
            "sha256", senha.encode("utf-8"), bytes.fromhex(sal), int(repeticoes)
        )
        return hmac.compare_digest(calculado, esperado)
    except (AttributeError, ValueError, TypeError):
        return False


def autenticar(usuario, senha):
    usuario = usuario.strip().casefold()
    for role, conta in zip(("admin", "visitante"), _contas()):
        if usuario == str(conta.get("usuario", "")).strip().casefold():
            if _conferir(senha, conta.get("senha_hash", "")):
                return {"usuario": str(conta["usuario"]), "perfil": role}
    return None


def usuario_admin():
    sessao = st.session_state.get("olist_auth")
    return isinstance(sessao, dict) and sessao.get("perfil") == "admin"


def _sair():
    # Remove a autenticação e os estados dos widgets.
    st.session_state.clear()
    st.rerun()


def _logo_html():
    """Usa exatamente a logo branca já existente no projeto."""
    arquivo = Path(__file__).resolve().parent.parent / "assets" / "olist_logo_branco_2024 1.png"
    if arquivo.is_file():
        conteudo = base64.b64encode(arquivo.read_bytes()).decode("ascii")
        return f'<img class="olist-login-logo" src="data:image/png;base64,{conteudo}" alt="Olist">'
    return '<span class="olist-login-title">olist</span>'


def exigir_login(pagina_inicial=False):
    sessao = st.session_state.get("olist_auth")
    if isinstance(sessao, dict) and sessao.get("perfil") in PERFIS:
        # Botão de sair com contraste adequado na sidebar azul-marinho,
        # mesmo quando as páginas aplicam seus próprios estilos globais.
        st.markdown("""
        <style>
        section[data-testid="stSidebar"] .st-key-olist_logout button,
        section[data-testid="stSidebar"] .st-key-olist_logout button:hover {
            background-color: #0647E8 !important;
            color: #FFFFFF !important;
            border: 1px solid #1765F5 !important;
            border-radius: 8px !important;
            width: 100% !important;
        }
        section[data-testid="stSidebar"] .st-key-olist_logout button:hover {
            background-color: #1765F5 !important;
        }
        section[data-testid="stSidebar"] .st-key-olist_logout button p,
        section[data-testid="stSidebar"] .st-key-olist_logout button span {
            color: #FFFFFF !important;
        }
        </style>
        """, unsafe_allow_html=True)
        with st.sidebar:
            st.divider()
            st.caption("Conta conectada")
            st.write(f"**{sessao['usuario']}**")
            st.caption(PERFIS[sessao["perfil"]])
            st.button("Sair da conta", type="primary", on_click=_sair, key="olist_logout", use_container_width=True)
        return

    # Sem sessão válida, exibe o login na página atual. Isso evita depender
    # de st.switch_page para retornar ao script principal no Streamlit Cloud.

    # Tema utilizado por Bia nas demais páginas: azul-marinho, azul e fundo claro.
    # Aplica o CSS apenas na página de login, sem afetar as telas internas.
    st.markdown("""
    <style>
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {
        display: none !important;
    }
    .stApp {background: #F3F6FC; color: #101B3F;}
    .block-container {max-width: 540px !important; padding-top: 7vh !important;}
    .olist-login-brand {
        background: #101B3F;
        border-radius: 14px;
        padding: 30px 24px 26px;
        text-align: center;
        box-shadow: 0 8px 22px rgba(16, 27, 63, .10);
    }
    .olist-login-logo {display: block; width: 132px; max-height: 73px;
        object-fit: contain; margin: 0 auto 14px;}
    .olist-login-title {font-size: 38px; font-weight: 800; color: white;
        letter-spacing: -2px;}
    .olist-login-sub {font-family: 'Inter', sans-serif; color: #C7D5FC;
        font-size: 12px; font-weight: 600; letter-spacing: 1px;}
    .olist-login-heading {font-family: 'Inter', sans-serif; color: #101B3F;
        font-size: 27px; font-weight: 750; text-align: center; margin-top: 26px;}
    .olist-login-hint {font-family: 'Inter', sans-serif; color: #64748B;
        text-align: center; margin-bottom: 14px; font-size: 14px;}
    [data-testid="stForm"] {background: #FFFFFF !important;
        border: 1px solid #E5EAF3 !important; border-radius: 12px !important;
        padding: 22px !important; box-shadow: 0 3px 16px rgba(16,27,63,.05);}
    [data-testid="stTextInput"] label {color: #101B3F !important;
        font-weight: 600 !important;}
    div[data-testid="stFormSubmitButton"] button {
        background: #0647E8 !important; color: white !important;
        border: 1px solid #0647E8 !important;
        border-radius: 9px !important; font-weight: 650 !important;
    }
    div[data-testid="stFormSubmitButton"] button:hover {
        background: #1765F5 !important; border-color: #1765F5 !important;
    }
    </style>
    """, unsafe_allow_html=True)
    st.markdown(
        '<div class="olist-login-brand">' + _logo_html() +
        '<div class="olist-login-sub">SISTEMA DE GESTÃO E ANÁLISE</div></div>'
        '<div class="olist-login-heading">Acesso ao sistema</div>'
        '<div class="olist-login-hint">Entre com as credenciais fornecidas pela equipe.</div>',
        unsafe_allow_html=True,
    )

    contas = _contas()
    if not all(c.get("usuario") and c.get("senha_hash") for c in contas):
        st.error("Contas não configuradas. Consulte o guia de instalação do login.")
        st.stop()

    if time.monotonic() < st.session_state.get("olist_bloqueio_ate", 0):
        st.error("Muitas tentativas. Aguarde 30 segundos para tentar novamente.")
        st.stop()

    with st.form("olist_form_login", clear_on_submit=False):
        usuario = st.text_input("Usuário", placeholder="Seu usuário")
        senha = st.text_input("Senha", type="password")
        enviar = st.form_submit_button("Entrar", type="primary", use_container_width=True)
    if enviar:
        resultado = autenticar(usuario, senha)
        if resultado:
            st.session_state["olist_auth"] = resultado
            st.session_state.pop("olist_tentativas", None)
            st.session_state.pop("olist_bloqueio_ate", None)
            st.rerun()
        falhas = st.session_state.get("olist_tentativas", 0) + 1
        st.session_state["olist_tentativas"] = falhas
        if falhas >= 5:
            st.session_state["olist_tentativas"] = 0
            st.session_state["olist_bloqueio_ate"] = time.monotonic() + 30
            st.error("Muitas tentativas. Aguarde 30 segundos para tentar novamente.")
        else:
            st.error("Usuário ou senha inválidos.")
    st.stop()
