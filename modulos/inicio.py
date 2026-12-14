from datetime import date, timedelta
import json
from pathlib import Path
import streamlit as st

SISTEMAS_EXTERNOS = [
    {
        "nome": "Rioprevidência",
        "descricao": "Portal institucional da Rioprevidência.",
        "url": "https://www.rj.gov.br/rioprevidencia/",
        "tag": "Portal Institucional",
    },
    {
        "nome": "SIRC",
        "descricao": "Sistema Nacional de Informações de Registro Civil.",
        "url": (
            "https://geridinss.dataprev.gov.br/cas/login?service=https%3A%2F%2Fsirc.dataprev.gov.br%2FSircInternet%2Ffaces%2Fpages%2Finicio.xhtml%3Bjsessionid%3DwZZDrRTQhJ3X5Z4519Y1LvKlvvbQfTTTKVk3tBk0XyZTlyTS3yNW%211778393825"
        ),
        "tag": "Óbitos & Cartórios",
    },
    {
        "nome": "CADPREV",
        "descricao": "Sistema de Informações dos RPPS.",
        "url": "https://cadprev.previdencia.gov.br/Cadprev/pages/index.xhtml",
        "tag": "RPPS / Previdência",
    },
    {
        "nome": "SICOPREV",
        "descricao": "Sistema de Controle Previdenciário.",
        "url": "https://sicoprev.rioprevidencia.rj.gov.br/index.php",
        "tag": "Gestão Interna",
    },
]

DIA_LIMITE_PADRAO = 15
DIA_INICIO_CICLO = 16
PRAZO_RETORNO_SIRC_DIAS = 5
ARQUIVO_PRAZO = (
    Path(__file__).resolve().parent.parent / "config" / "prazo_folha.json"
)


def _data_padrao_dia_15(hoje: date | None = None) -> date:
  hoje = hoje or date.today()
  if hoje.day <= DIA_LIMITE_PADRAO:
    return date(hoje.year, hoje.month, DIA_LIMITE_PADRAO)
  if hoje.month == 12:
    return date(hoje.year + 1, 1, DIA_LIMITE_PADRAO)
  return date(hoje.year, hoje.month + 1, DIA_LIMITE_PADRAO)


def _carregar_data_limite(hoje: date | None = None) -> date:
  hoje = hoje or date.today()
  padrao = _data_padrao_dia_15(hoje)

  if not ARQUIVO_PRAZO.exists():
    return padrao

  try:
    dados = json.loads(ARQUIVO_PRAZO.read_text(encoding="utf-8"))
    data_salva = date.fromisoformat(str(dados.get("data_limite", "")))

    # Se a data salva já ultrapassou o dia de hoje, assume automaticamente o dia 15
    if hoje > data_salva:
      _salvar_data_limite(padrao)
      return padrao

    return data_salva
  except Exception:
    return padrao


def _salvar_data_limite(data_alvo: date) -> None:
  ARQUIVO_PRAZO.parent.mkdir(parents=True, exist_ok=True)
  payload = {"data_limite": data_alvo.isoformat()}
  ARQUIVO_PRAZO.write_text(
      json.dumps(payload, ensure_ascii=False, indent=2),
      encoding="utf-8",
  )


def _calcular_inicio_ciclo(alvo: date) -> date:
  # Início no dia 16 do mês anterior à data limite
  if alvo.month == 1:
    return date(alvo.year - 1, 12, DIA_INICIO_CICLO)
  return date(alvo.year, alvo.month - 1, DIA_INICIO_CICLO)


def _calcular_prazo_fechamento(alvo: date, hoje: date | None = None) -> dict:
  hoje = hoje or date.today()
  inicio_ciclo = _calcular_inicio_ciclo(alvo)
  limite_envio_sirc = alvo - timedelta(days=PRAZO_RETORNO_SIRC_DIAS)

  dias_restantes = (alvo - hoje).days
  dias_para_envio_sirc = (limite_envio_sirc - hoje).days
  total_dias_ciclo = max((alvo - inicio_ciclo).days, 1)
  dias_decorridos = max(min((hoje - inicio_ciclo).days, total_dias_ciclo), 0)
  progresso = dias_decorridos / total_dias_ciclo

  return {
      "alvo": alvo,
      "inicio_ciclo": inicio_ciclo,
      "limite_envio_sirc": limite_envio_sirc,
      "dias_restantes": dias_restantes,
      "dias_para_envio_sirc": dias_para_envio_sirc,
      "progresso": progresso,
  }


def _classificar_prazo(dias: int) -> dict:
  if dias < 0:
    return {
        "rotulo": "× Fora do prazo",
        "cor_texto": "#111827",
        "cor_fundo": "#e5e7eb",
        "cor_borda": "#9ca3af",
        "cor_barra": "#111827",
        "icone": "⚫",
    }
  if dias > 5:
    return {
        "rotulo": "↑ No prazo",
        "cor_texto": "#166534",
        "cor_fundo": "#dcfce7",
        "cor_borda": "#86efac",
        "cor_barra": "#16a34a",
        "icone": "🟢",
    }
  if dias >= 3:
    return {
        "rotulo": "• Atenção",
        "cor_texto": "#92400e",
        "cor_fundo": "#fef3c7",
        "cor_borda": "#fcd34d",
        "cor_barra": "#d97706",
        "icone": "🟡",
    }
  return {
      "rotulo": "↓ Urgente",
      "cor_texto": "#991b1b",
      "cor_fundo": "#fee2e2",
      "cor_borda": "#fca5a5",
      "cor_barra": "#dc2626",
      "icone": "🔴",
  }


def _on_change_data_limite() -> None:
  selecionada = st.session_state.get("input_data_limite_folha")
  if isinstance(selecionada, date):
    _salvar_data_limite(selecionada)


def _render_prazo_folha():
  data_atual = _carregar_data_limite()

  if "input_data_limite_folha" not in st.session_state:
    st.session_state["input_data_limite_folha"] = data_atual

  st.markdown(
      """
      <style>
          div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div,
          div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div[data-testid="stVerticalBlock"] {
              height: 100%;
          }
          .quadro-prazo-uniforme,
          div[data-testid="stVerticalBlock"]:has(> div[data-testid="stMarkdown"] .marcador-quadro-cal) {
              background: #ffffff;
              border: 1px solid #e2e8f0;
              border-radius: 10px;
              padding: 12px 14px;
              height: 100%;
              min-height: 112px;
              box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
              display: flex;
              flex-direction: column;
              justify-content: space-between;
              box-sizing: border-box;
          }
          div[data-testid="stDateInput"] {
              margin-bottom: 0;
          }
          div[data-testid="stDateInput"] > label {
              font-size: 0.78rem !important;
              font-weight: 600 !important;
              color: #64748b !important;
              margin-bottom: 4px !important;
          }
      </style>
      """,
      unsafe_allow_html=True,
  )

  col_cal, col_barra, col_metrica = st.columns(
      [1.15, 2.15, 1.15], vertical_alignment="center"
  )

  with col_cal:
    st.markdown(
        '<span class="marcador-quadro-cal"></span>', unsafe_allow_html=True
    )
    data_escolhida = st.date_input(
        "📅 Encerramento da folha",
        key="input_data_limite_folha",
        format="DD/MM/YYYY",
        on_change=_on_change_data_limite,
    )

  alvo = data_escolhida if isinstance(data_escolhida, date) else data_atual
  info = _calcular_prazo_fechamento(alvo)
  sirc_fmt = info["limite_envio_sirc"].strftime("%d/%m/%Y")
  dias = info["dias_restantes"]
  dias_sirc = info["dias_para_envio_sirc"]

  faixa_folha = _classificar_prazo(dias)
  faixa_sirc = _classificar_prazo(dias_sirc)
  pct_barra = max(min(info["progresso"] * 100, 100.0), 0.0)

  if dias == 0:
    texto_folha = "Hoje é o dia do fechamento da folha"
  elif dias < 0:
    dias_passados = abs(dias)
    plural = "dia" if dias_passados == 1 else "dias"
    texto_folha = f"Data limite encerrada há {dias_passados} {plural}"
  else:
    plural = "dia" if dias == 1 else "dias"
    texto_folha = f"Fechamento da folha: Faltam {dias} {plural}"

  with col_barra:
    st.markdown(
        f"""
        <div class="quadro-prazo-uniforme">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                <span style="font-size:0.92rem;font-weight:700;color:#0f172a;">
                    {faixa_folha["icone"]} {texto_folha}
                </span>
                <span style="font-size:0.60rem;font-weight:600;color:{faixa_folha["cor_texto"]};white-space:nowrap;">
                    {pct_barra:.0f}% do período 
                </span>
            </div>
            <div style="
                width:100%;
                height:10px;
                background:#f1f5f9;
                border-radius:999px;
                overflow:hidden;
            ">
                <div style="
                    width:{pct_barra:.1f}%;
                    height:100%;
                    background:{faixa_folha["cor_barra"]};
                    border-radius:999px;
                "></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

  with col_metrica:
    st.markdown(
        f"""
        <div class="quadro-prazo-uniforme">
            <div style="font-size:0.78rem;color:#64748b;margin-bottom:2px;">Limite Envio SIRC</div>
            <div style="font-size:1.3rem;font-weight:700;color:#0f172a;margin-bottom:6px;">{sirc_fmt}</div>
            <div>
                <span style="
                    display:inline-block;
                    font-size:0.75rem;
                    font-weight:700;
                    color:{faixa_sirc["cor_texto"]};
                    background:{faixa_sirc["cor_fundo"]};
                    border:1px solid {faixa_sirc["cor_borda"]};
                    padding:2px 8px;
                    border-radius:999px;
                ">{faixa_sirc["rotulo"]}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_card_sistema(item: dict):
  st.markdown(
      f"""
      <div style="
          background:#ffffff;
          border:1px solid #e2e8f0;
          border-radius:10px;
          padding:12px 14px;
          margin-bottom:8px;
      ">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px;">
              <strong style="font-size:0.95rem;color:#0f172a;">{item["nome"]}</strong>
              <span style="font-size:0.72rem;color:#0056b3;background:#eff6ff;border:1px solid #bfdbfe;padding:2px 8px;border-radius:999px;">{item["tag"]}</span>
          </div>
          <div style="font-size:0.82rem;color:#475569;margin-bottom:8px;">{item["descricao"]}</div>
      </div>
      """,
      unsafe_allow_html=True,
  )
  st.link_button(
      f"Acessar {item['nome']} ↗", item["url"], use_container_width=True
  )


def render_inicio():
  st.markdown("## ⚡ Automações COOAB")
  st.markdown(
      "Ambiente de apoio às rotinas da COOAB para conferência ,"
      " cruzamento de bases, processamento em lotes do SIRC e"
      " consultas via APIs."
  )

  _render_prazo_folha()

  st.markdown("<br>", unsafe_allow_html=True)
  st.markdown("##### 🔗 Acesso Rápido aos Sistemas")

  for i in range(0, len(SISTEMAS_EXTERNOS), 2):
    col_esq, col_dir = st.columns(2)
    with col_esq:
      _render_card_sistema(SISTEMAS_EXTERNOS[i])
    if i + 1 < len(SISTEMAS_EXTERNOS):
      with col_dir:
        _render_card_sistema(SISTEMAS_EXTERNOS[i + 1])

  st.markdown("<br>", unsafe_allow_html=True)
  st.info(
      "Os arquivos e processamentos ocorrem na sessão atual sem histórico"
      " automático. Lembre-se de salvar ou baixar os resultados antes de"
      " encerrar."
  )

  st.markdown(
    """
    <style>
        .link-historico {
            font-size: 0.82rem;
            color: #64748b;
            margin-top: -8px;
            margin-bottom: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

  if st.button(
      "📋 Consultar histórico de atividades",
      use_container_width=True,
  ):
    st.session_state.modulo_ativo = "historico"
    st.rerun()