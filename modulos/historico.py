
import json
import os
import tempfile
import threading
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st


ARQUIVO_HISTORICO = (
    Path(__file__).resolve().parent.parent
    / "dados"
    / "historico_atividades.json"
)

_LOCK_HISTORICO = threading.Lock()


def carregar_historico() -> list:
    if not ARQUIVO_HISTORICO.exists():
        return []

    try:
        with ARQUIVO_HISTORICO.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        return dados if isinstance(dados, list) else []

    except (json.JSONDecodeError, OSError):
        st.error("Não foi possível ler o arquivo de histórico.")
        return []


def registrar_atividade(usuario: str, modulo: str, atividade: str) -> None:
    if not usuario or not modulo or not atividade:
        return

    agora = datetime.now()

    novo_registro = {
        "data": agora.strftime("%d/%m/%Y"),
        "horario": agora.strftime("%H:%M:%S"),
        "usuario": usuario,
        "modulo": modulo,
        "atividade": atividade,
    }

    with _LOCK_HISTORICO:
        ARQUIVO_HISTORICO.parent.mkdir(
            parents=True, exist_ok=True
        )

        historico = carregar_historico()
        historico.append(novo_registro)

        arquivo_temp = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                suffix=".tmp",
                dir=ARQUIVO_HISTORICO.parent,
                delete=False,
            ) as arquivo:
                json.dump(
                    historico,
                    arquivo,
                    ensure_ascii=False,
                    indent=2,
                )
                arquivo_temp = arquivo.name

            os.replace(arquivo_temp, ARQUIVO_HISTORICO)

        finally:
            if arquivo_temp and os.path.exists(arquivo_temp):
                os.remove(arquivo_temp)


def limpar_filtros_historico():
    st.session_state["filtro_data_historico"] = None
    st.session_state["filtro_usuario_historico"] = "Todos"

def render_historico():
    st.markdown("## 📋 Histórico de Atividades")
    st.markdown(
        "Consulte as atividades realizadas pelos usuários "
        "no ambiente de Automações COOAB."
    )

    historico = carregar_historico()

    if not historico:
        st.info("Ainda não existem atividades registradas.")
        return

    df = pd.DataFrame(historico)

    colunas = [
        "data",
        "horario",
        "usuario",
        "modulo",
        "atividade",
    ]

    # Garantir a estrutura dos registros
    for coluna in colunas:
        if coluna not in df.columns:
            df[coluna] = ""

    df = df[colunas].fillna("")

    # Converter datas para permitir ordenação e filtragem
    df["_data"] = pd.to_datetime(
        df["data"],
        format="%d/%m/%Y",
        errors="coerce",
    )

    df = df.sort_values(
        by=["_data", "horario"],
        ascending=[False, False],
    )

    

    st.markdown("### 🔎 Filtros")

    col_data, col_usuario, col_limpar = st.columns([2, 2, 1])

    with col_data:
        data_filtro = st.date_input(
            "Data da atividade",
            value=None,
            format="DD/MM/YYYY",
            key="filtro_data_historico",
        )

    with col_usuario:
        usuarios = sorted(
            u for u in df["usuario"].unique() if str(u).strip()
        )

        usuario_filtro = st.selectbox(
            "Usuário",
            options=["Todos"] + usuarios,
            index=0,
            key="filtro_usuario_historico",
        )

    with col_limpar:
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button(
            "🧹 Limpar filtros",
            use_container_width=True,
            key="limpar_filtros_historico",
            on_click=limpar_filtros_historico,
        ):
            pass

    # Aplicação dos filtros
    df_filtrado = df.copy()

    if data_filtro is not None:
        df_filtrado = df_filtrado[
            df_filtrado["_data"].dt.date == data_filtro
        ]

    if usuario_filtro != "Todos":
        df_filtrado = df_filtrado[
            df_filtrado["usuario"] == usuario_filtro
        ]

    df_filtrado = df_filtrado.drop(columns=["_data"])


    st.divider()

    st.markdown("### Resultados")

    st.caption(
        f"{len(df_filtrado)} atividade(s) encontrada(s)."
    )

    if df_filtrado.empty:
        st.info(
            "Nenhuma atividade encontrada para os filtros selecionados."
        )
    else:
        df_exibicao = df_filtrado.rename(
            columns={
                "data": "Data",
                "horario": "Horário",
                "usuario": "Usuário",
                "modulo": "Módulo",
                "atividade": "Atividade",
            }
        )

        st.dataframe(
            df_exibicao,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Data": st.column_config.TextColumn(
                    "Data", width="small"
                ),
                "Horário": st.column_config.TextColumn(
                    "Horário", width="small"
                ),
                "Usuário": st.column_config.TextColumn(
                    "Usuário", width="medium"
                ),
                "Módulo": st.column_config.TextColumn(
                    "Módulo", width="medium"
                ),
                "Atividade": st.column_config.TextColumn(
                    "Atividade", width="large"
                ),
            },
        )
