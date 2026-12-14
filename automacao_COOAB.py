
import os
import streamlit as st

from modulos.apis import render_apis
from modulos.cruzamento import render_cruzamento
from modulos.inicio import render_inicio
from modulos.sirc import render_sirc
from modulos.historico import render_historico
from modulos.central_ajuda import render_central_ajuda


# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Automações COOAB | Rioprevidência",
    page_icon="📊",
    layout="wide",
)


# ==========================================
# AUTENTICAÇÃO DE DEMONSTRAÇÃO
# ==========================================

MODO_TESTE = True

USUARIO_TESTE = "usuario.teste"
SENHA_TESTE = "123456"


def formatar_usuario_sobrenome(usuario_digitado: str) -> str:
    return (
        usuario_digitado
        .strip()
        .split("@")[0]
        .split("\\")[-1]
        .lower()
    )


def autenticar_rede(usuario: str, senha: str) -> tuple[bool, str]:

    if MODO_TESTE:
        if usuario.strip() == USUARIO_TESTE and senha == SENHA_TESTE:
            return True, ""

        return False, "Usuário ou senha inválidos."

    return False, "Autenticação não configurada."


# ==========================================
# ESTILIZAÇÃO
# ==========================================

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 2.5rem;
            max-width: 1280px;
        }

        .quadro-titulo {
            font-size: 0.90rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 2px;
        }

        .quadro-subtitulo {
            font-size: 0.75rem;
            color: #64748b;
            margin-bottom: 6px;
        }

        .bloco-secao-titulo {
            font-size: 1.02rem;
            font-weight: 700;
            color: #0f172a;
            margin-top: 6px;
            margin-bottom: 8px;
        }

        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 10px 14px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
        }

        div[data-testid="stForm"] {
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 14px 16px;
        }

        /* Botão ativo do menu lateral */
        section[data-testid="stSidebar"] button[kind="primary"] {
            background-color: #0056b3;
            border-color: #0056b3;
            color: #ffffff;
        }

        section[data-testid="stSidebar"] button[kind="primary"]:hover {
            background-color: #004085;
            border-color: #004085;
            color: #ffffff;
        }

        /* Botões inativos do menu lateral */
        section[data-testid="stSidebar"] button[kind="secondary"] {
            background-color: #f8fafc;
            border-color: #cbd5e1;
            color: #0f172a;
        }

        section[data-testid="stSidebar"] button[kind="secondary"]:hover {
            border-color: #0056b3;
            color: #0056b3;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# CONTROLE DE SESSÃO
# ==========================================

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = ""

if "modulo_ativo" not in st.session_state:
    st.session_state.modulo_ativo = "inicio"

if "ajuda_secao" not in st.session_state:
    st.session_state.ajuda_secao = "visao_geral"

if "processado" not in st.session_state:
    st.session_state.processado = False
    st.session_state.df_INATIVOS_CIVIL = None
    st.session_state.df_INATIVOS_MILITAR_RP = None
    st.session_state.df_INATIVOS_MILITAR_SEPM = None
    st.session_state.df_INATIVOS_MILITAR_SEDEC = None
    st.session_state.df_PENSIONISTAS = None
    st.session_state.df_PENSAO_ESPECIAL_SEPM = None
    st.session_state.df_PENSAO_ESPECIAL_SEDEC = None
    st.session_state.quantitativos = {}

if "upload_id" not in st.session_state:
    st.session_state.upload_id = 0


# ==========================================
# TELA DE LOGIN
# ==========================================

if not st.session_state.autenticado:

    st.markdown(
        "<div style='height: 10vh;'></div>",
        unsafe_allow_html=True
    )

    _, col_login, _ = st.columns([1, 1, 1])

    with col_login:

        logo_path = "Logo Rioprevidência Horizontal poli.png"

        if os.path.exists(logo_path):
            st.image(logo_path, use_container_width=True)
        else:
            st.warning(f"Logo '{logo_path}' não encontrada.")

        st.markdown("### 🔐 Login de Demonstração")

        with st.form("form_login_rede"):

            usuario_input = st.text_input(
                "Usuário"
            )

            senha_input = st.text_input(
                "Senha",
                type="password"
            )

            entrar = st.form_submit_button(
                "Entrar",
                use_container_width=True
            )

        if entrar:

            ok, msg = autenticar_rede(
                usuario_input,
                senha_input
            )

            if ok:

                st.session_state.autenticado = True

                st.session_state.usuario_logado = (
                    formatar_usuario_sobrenome(usuario_input)
                )

                st.rerun()

            else:
                st.error(msg)

    st.stop()


# ==========================================
# MENU LATERAL
# ==========================================

with st.sidebar:

    logo_path = "Logo Rioprevidência Horizontal poli.png"

    col_logo, col_info = st.columns(
        [5, 1],
        vertical_alignment="center"
    )

    with col_logo:

        if os.path.exists(logo_path):
            st.image(logo_path, width=210)
        else:
            st.warning("Logo não encontrada.")

    with col_info:

        st.button(
            "ℹ️",
            key="info_versao",
            help=(
                "Automações COOAB\n\n"
                "Versão: 1.2\n\n"
                "Desenvolvimento: Romulo Tosta Gonçalves"
            ),
            type="tertiary",
        )

    st.markdown("### ▶️ Menu")

    if st.button(
        "🏠 Página Inicial",
        type=(
            "primary"
            if st.session_state.modulo_ativo == "inicio"
            else "secondary"
        ),
        use_container_width=True,
    ):
        st.session_state.modulo_ativo = "inicio"
        st.query_params.clear()
        st.rerun()

    if st.button(
        "📊 Cruzamento Previdenciário",
        type=(
            "primary"
            if st.session_state.modulo_ativo == "cruzamento"
            else "secondary"
        ),
        use_container_width=True,
    ):
        st.session_state.modulo_ativo = "cruzamento"
        st.query_params.clear()
        st.rerun()

    if st.button(
        "⚙️ Integração SIRC",
        type=(
            "primary"
            if st.session_state.modulo_ativo == "sirc"
            else "secondary"
        ),
        use_container_width=True,
    ):
        st.session_state.modulo_ativo = "sirc"
        st.query_params.clear()
        st.rerun()

    if st.button(
        "🔌 API's",
        type=(
            "primary"
            if st.session_state.modulo_ativo == "apis"
            else "secondary"
        ),
        use_container_width=True,
    ):
        st.session_state.modulo_ativo = "apis"
        st.query_params.clear()
        st.rerun()

    st.divider()

    if st.button(
        "📚 Central de Ajuda",
        type=(
            "primary"
            if st.session_state.modulo_ativo == "central_ajuda"
            else "secondary"
        ),
        use_container_width=True,
    ):
        st.session_state.modulo_ativo = "central_ajuda"
        st.query_params.clear()
        st.rerun()

    if st.button(
        "🚪 Sair",
        use_container_width=True
    ):

        st.session_state.autenticado = False
        st.session_state.usuario_logado = ""
        st.session_state.modulo_ativo = "inicio"

        st.rerun()


# ==========================================
# ROTEAMENTO DOS MÓDULOS
# ==========================================

if st.session_state.modulo_ativo == "inicio":

    st.markdown(
        f"### Bem-vindo, {st.session_state.usuario_logado}"
    )

    render_inicio()

elif st.session_state.modulo_ativo == "cruzamento":

    render_cruzamento()

elif st.session_state.modulo_ativo == "sirc":

    render_sirc()

elif st.session_state.modulo_ativo == "apis":

    render_apis()

elif st.session_state.modulo_ativo == "historico":

    render_historico()

elif st.session_state.modulo_ativo == "central_ajuda":

    render_central_ajuda()
