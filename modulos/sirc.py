import json
import os
from modulos.utils import (
    formatar_numero_br,
    processar_inativos_sirc,
    processar_pensionistas_sirc,
)
from modulos.historico import registrar_atividade
import pandas as pd
import streamlit as st


def _init_sirc_state():
  defaults = {
      "sirc_processado": False,
      "sirc_pasta_destino": "",
      "sirc_arquivos_salvos": [],
      "sirc_resumo_bases": [],
      "sirc_uploader_key": 0,
      "sirc_tipo_layout": "Óbitos",
      "sirc_categoria_base": "Inativos",
      "sirc_subtipo_inativo": "Civil",
      "sirc_subtipo_pensionista": "Pensão",
  }
  for k, v in defaults.items():
    if k not in st.session_state:
      st.session_state[k] = v


def _limpar_resultado_sirc():
  st.session_state.sirc_processado = False
  st.session_state.sirc_pasta_destino = ""
  st.session_state.sirc_arquivos_salvos = []
  st.session_state.sirc_resumo_bases = []


def _resetar_tela_sirc():
  _limpar_resultado_sirc()
  st.session_state.sirc_tipo_layout = "Óbitos"
  st.session_state.sirc_categoria_base = "Inativos"
  st.session_state.sirc_subtipo_inativo = "Civil"
  st.session_state.sirc_subtipo_pensionista = "Pensão"
  st.session_state.sirc_uploader_key += 1


def render_sirc():
  _init_sirc_state()

  st.markdown(
      """
      <style>
      .quadro-base {
          background-color: #ffffff;
          border: 1px solid #d1d5db;
          border-radius: 10px;
          padding: 12px 10px;
          margin-bottom: 10px;
          box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
          text-align: center;
      }
      .quadro-titulo {
          font-size: 0.85rem;
          font-weight: 700;
          color: #111827;
          margin-bottom: 6px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
      }
      .quadro-valor {
          font-size: 1.15rem;
          font-weight: 700;
          color: #1f2937;
          line-height: 1.2;
      }
      .quadro-sub {
          font-size: 0.8rem;
          color: #4b5563;
          margin-top: 4px;
      }
      </style>
      """,
      unsafe_allow_html=True,
  )

  st.title("🔄 Integração SIRC / SIGRH")
  st.caption("Ferramenta para conversão e processamento de bases de dados.")
  st.divider()

  aba_gerar, aba_extrair = st.tabs(
      ["▶️ Gerar JSON (CSV para SIRC)", "▶️ Converter Retorno (JSON para CSV)"]
  )

  # ABA 1: GERAR JSON (CSV -> JSON)
  with aba_gerar:
    st.subheader("Gerar Arquivos JSON")

    with st.container(border=True):
      st.selectbox(
          "Selecione o Tipo de Batimento:",
          ["Óbitos", "Casamento (Em desenvolvimento)"],
          key="sirc_tipo_layout",
          on_change=_limpar_resultado_sirc,
      )

      st.radio(
          "Selecione a categoria da base:",
          ["Inativos", "Pensionistas"],
          horizontal=True,
          key="sirc_categoria_base",
          on_change=_limpar_resultado_sirc,
      )

      subtipo_inativo = None
      subtipo_pensionista = None

      if st.session_state.sirc_categoria_base == "Inativos":
        subtipo_inativo = st.radio(
            "Selecione o tipo de inativo:",
            ["Civil", "Militar"],
            horizontal=True,
            key="sirc_subtipo_inativo",
            on_change=_limpar_resultado_sirc,
        )
      else:
        subtipo_pensionista = st.radio(
            "Selecione o tipo de benefício:",
            ["Pensão", "Pensão Especial"],
            horizontal=True,
            key="sirc_subtipo_pensionista",
            on_change=_limpar_resultado_sirc,
        )

      uploaded_file = st.file_uploader(
          "Arraste ou selecione o arquivo CSV da base:",
          type=["csv"],
          key=f"sirc_uploader_csv_{st.session_state.sirc_uploader_key}",
          on_change=_limpar_resultado_sirc,
      )

    arquivo_carregado = uploaded_file is not None

    if arquivo_carregado:
      st.success(
          f"📁 Arquivo pronto: **{uploaded_file.name}**"
          f" ({uploaded_file.size / (1024 * 1024):.2f} MB)"
      )

    col_btn1, col_btn2, _ = st.columns([2.2, 1.2, 2.6])

    with col_btn1:
      botao_executar = st.button(
          "🚀 Processar e Salvar",
          disabled=(
              not arquivo_carregado
              or st.session_state.sirc_processado
              or st.session_state.sirc_tipo_layout != "Óbitos"
          ),
          use_container_width=True,
          type="primary",
      )

    with col_btn2:
      if st.button(
          "🧹 Limpar Tudo",
          use_container_width=True,
          on_click=_resetar_tela_sirc,
      ):
        st.rerun()

    # Execução do Processamento e Salvamento
    if (
        arquivo_carregado
        and botao_executar
        and not st.session_state.sirc_processado
        and st.session_state.sirc_tipo_layout == "Óbitos"
    ):
      status_text = st.empty()

      try:
        if st.session_state.sirc_categoria_base == "Inativos":
          rotulo_processo = f"inativos {str(subtipo_inativo).lower()}"
        else:
          rotulo_processo = str(subtipo_pensionista).lower()

        status_text.text(f"Processando arquivo CSV ({rotulo_processo})...")

        caminho_downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        pasta_sirc = os.path.join(caminho_downloads, "SIRC em Lotes")
        os.makedirs(pasta_sirc, exist_ok=True)

        if st.session_state.sirc_categoria_base == "Inativos":
          arquivos_gerados, resumo_bases = processar_inativos_sirc(
              uploaded_file, pasta_sirc, subtipo_inativo
          )
        else:
          arquivos_gerados, resumo_bases = processar_pensionistas_sirc(
              uploaded_file, pasta_sirc, subtipo_pensionista
          )

        status_text.empty()

        if arquivos_gerados:
          st.session_state.sirc_pasta_destino = pasta_sirc
          st.session_state.sirc_arquivos_salvos = arquivos_gerados
          st.session_state.sirc_resumo_bases = resumo_bases
          st.session_state.sirc_processado = True

          registrar_atividade(
              usuario=st.session_state.get(
                  "usuario_logado", "Não identificado"
              ),
              modulo="Integração SIRC",
              atividade=f"Processamento de {rotulo_processo}",
          )

          st.rerun()
        else:
          st.error(
              "Nenhum registro válido encontrado para a categoria selecionada."
          )

      except Exception as e:
        status_text.empty()
        st.error(f"Erro no processamento: {str(e)}")

    # Mensagem de sucesso
    if st.session_state.sirc_processado:
      total_arquivos = len(st.session_state.sirc_arquivos_salvos)
      lista_nomes = "\n".join(
          f"- `{nome}`" for nome in st.session_state.sirc_arquivos_salvos
      )
      st.success("✅ Processamento concluído com sucesso!")

      resumo = st.session_state.sirc_resumo_bases
      if resumo:
        st.markdown("📝 Registros e Lotes por Base")
        cols_base = st.columns(3)
        for idx, item in enumerate(resumo[:3]):
          qtd_fmt = formatar_numero_br(item["quantidade"])
          texto_lotes = (
              "1 lote" if item["lotes"] == 1 else f"{item['lotes']} lotes"
          )
          with cols_base[idx]:
            st.markdown(
                f"""
                <div class="quadro-base">
                    <div class="quadro-titulo" title="{item["base"]}">{item["base"]}</div>
                    <div class="quadro-valor">{qtd_fmt}</div>
                    <div class="quadro-sub">{texto_lotes}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

      st.info(
          f"📂 **{total_arquivos} arquivo(s) JSON gerado(s) e salvo(s) na"
          f" pasta:**\n\n`{st.session_state.sirc_pasta_destino}`\n\n{lista_nomes}"
      )

  # ABA 2: CONVERTER RESPOSTA (JSON -> CSV)
  with aba_extrair:
    st.markdown("****** EM DESENVOLVIMENTO ******")
    st.subheader("Converter Retorno do SIRC para CSV")
    st.markdown(
        "Faça o upload do arquivo JSON retornado pela Dataprev para convertê-lo"
        " em planilha."
    )

    uploaded_json = st.file_uploader(
        "Selecione o arquivo JSON de retorno do SIRC:",
        type=["json"],
        key=f"sirc_uploader_json_{st.session_state.sirc_uploader_key}",
    )

    json_carregado = uploaded_json is not None

    botao_converter = st.button(
        "🔄 Converter JSON para CSV",
        disabled=not json_carregado,
        use_container_width=True,
        type="primary",
    )

    if json_carregado and botao_converter:
      try:
        dados_json = json.load(uploaded_json)
        df_retorno = pd.DataFrame(dados_json)

        csv_buffer = df_retorno.to_csv(
            index=False, sep=";", encoding="utf-8-sig"
        )

        st.download_button(
            label="📥 Baixar Resultado em CSV",
            data=csv_buffer,
            file_name="retorno_sirc_convertido.csv",
            mime="text/csv",
            use_container_width=True,
        )
      except Exception as e:
        st.error(f"Erro ao converter arquivo JSON: {str(e)}")