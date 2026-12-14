import os
from ldap3 import Connection, NTLM, SIMPLE, Server
from modulos.apis import render_apis
from modulos.cruzamento import render_cruzamento
from modulos.inicio import render_inicio
from modulos.sirc import render_sirc
from modulos.historico import render_historico
from modulos.central_ajuda import render_central_ajuda
import streamlit as st

st.set_page_config(
    page_title="Automações COOAB | Rioprevidência",
    page_icon="📊",
    layout="wide",
)

LDAP_DOMAIN_NETBIOS = os.getenv("LDAP_DOMAIN_NETBIOS", "RIOPREV")
LDAP_DOMAIN_DNS = os.getenv("LDAP_DOMAIN_DNS", "rioprevidencia.rj.gov.br")
LDAP_SERVERS = [
    "ldap://rioprevad01.rioprevidencia.rj.gov.br",
    "ldap://srv-rioprev-ad.rioprevidencia.rj.gov.br",
    "ldap://jade.rioprevidencia.rj.gov.br",
]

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

        /* Botão ativo do menu lateral em azul */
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



def formatar_usuario_sobrenome(usuario_digitado: str) -> str:
  return usuario_digitado.strip().split("@")[0].split("\\")[-1].lower()


def autenticar_rede(usuario: str, senha: str) -> tuple[bool, str]:
  usuario_limpo = usuario.strip()
  if not usuario_limpo or not senha:
    return False, "Informe usuário e senha da rede."

  login_base = usuario_limpo.split("@")[0].split("\\")[-1].strip()

  candidatos_auth = []
  if "\\" in usuario_limpo or "@" in usuario_limpo:
    candidatos_auth.append((usuario_limpo, NTLM))
  if LDAP_DOMAIN_NETBIOS:
    candidatos_auth.append((f"{LDAP_DOMAIN_NETBIOS}\\{login_base}", NTLM))
  if LDAP_DOMAIN_DNS:
    candidatos_auth.append((f"{login_base}@{LDAP_DOMAIN_DNS}", SIMPLE))

  ultimo_erro = "Usuário ou senha inválidos."

  for ldap_url in LDAP_SERVERS:
    try:
      server = Server(ldap_url, get_info=False, connect_timeout=4)
      for conta, metodo_auth in candidatos_auth:
        try:
          conn = Connection(
              server,
              user=conta,
              password=senha,
              authentication=metodo_auth,
              auto_bind=True,
          )
          conn.unbind()
          return True, ""
        except Exception:
          continue
    except Exception:
      ultimo_erro = "Não foi possível conectar aos servidores de rede."
      continue

  return False, ultimo_erro


if "autenticado" not in st.session_state:
  st.session_state.autenticado = False
if "usuario_logado" not in st.session_state:
  st.session_state.usuario_logado = ""

# Tela de login
if not st.session_state.autenticado:
  st.markdown("<div style='height: 10vh;'></div>", unsafe_allow_html=True)

  _, col_login, _ = st.columns([1, 1, 1])
  with col_login:
    logo_path = "Logo Rioprevidência Horizontal poli.png"
    if os.path.exists(logo_path):
      st.image(logo_path, use_container_width=True)
    else:
      st.warning(f"⚠️ Logo '{logo_path}' não encontrada.")

    st.markdown("### 🔐 Login de Rede")

    with st.form("form_login_rede"):
      usuario_input = st.text_input("Usuário de rede (ex.: nome.sobrenome)")
      senha_input = st.text_input("Senha de rede", type="password")
      entrar = st.form_submit_button("Entrar", use_container_width=True)

    if entrar:
      ok, msg = autenticar_rede(usuario_input, senha_input)
      if ok:
        st.session_state.autenticado = True
        st.session_state.usuario_logado = formatar_usuario_sobrenome(
            usuario_input
        )
        st.rerun()
      else:
        st.error(msg)

  st.stop()

# Estado global da aplicação
if "modulo_ativo" not in st.session_state:
  st.session_state.modulo_ativo = "inicio"

# Estado da Central de Ajuda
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


# Menu lateral
with st.sidebar:
    logo_path = "Logo Rioprevidência Horizontal poli.png"

    col_logo, col_info = st.columns([5, 1], vertical_alignment="center")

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

    if st.button("🚪 Sair", use_container_width=True):
        st.session_state.autenticado = False
        st.session_state.usuario_logado = ""
        st.rerun()


# Roteamento
if st.session_state.modulo_ativo == "inicio":
  st.markdown(f"### Bem-vindo, {st.session_state.usuario_logado}")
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