
import json
import os
import tempfile
import threading
from datetime import datetime
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


ARQUIVO_HISTORICO = (
    Path(__file__).resolve().parent.parent
    / "dados"
    / "historico_atividades.json"
)

_LOCK_HISTORICO = threading.Lock()


# ==========================================================
# LEITURA DO HISTÓRICO
# ==========================================================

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


# ==========================================================
# REGISTRO DE ATIVIDADES
# ==========================================================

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


# ==========================================================
# LIMPAR FILTROS
# ==========================================================

def limpar_filtros_historico():
    st.session_state["filtro_data_historico"] = None
    st.session_state["filtro_usuario_historico"] = "Todos"
    st.session_state["filtro_modulo_historico"] = "Todos"


# ==========================================================
# DASHBOARD E HISTÓRICO
# ==========================================================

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

    # Garantir valores em formato de texto
    for coluna in colunas:
        df[coluna] = df[coluna].astype(str)

    # Converter datas
    df["_data"] = pd.to_datetime(
        df["data"],
        format="%d/%m/%Y",
        errors="coerce",
    )

    # Ordenar registros
    df = df.sort_values(
        by=["_data", "horario"],
        ascending=[False, False],
    )

    # ======================================================
    # FILTROS
    # ======================================================

    st.markdown("### 🔎 Filtros")

    col_data, col_usuario, col_modulo, col_limpar = st.columns(
        [2, 2, 2, 1.3],
        vertical_alignment="bottom",
    )

    with col_data:
        data_filtro = st.date_input(
            "Data da atividade",
            value=None,
            format="DD/MM/YYYY",
            key="filtro_data_historico",
        )

    with col_usuario:
        usuarios = sorted(
            u for u in df["usuario"].unique() if u.strip()
        )

        usuario_filtro = st.selectbox(
            "Usuário",
            options=["Todos"] + usuarios,
            key="filtro_usuario_historico",
        )

    with col_modulo:
        modulos = sorted(
            m for m in df["modulo"].unique() if m.strip()
        )

        modulo_filtro = st.selectbox(
            "Módulo",
            options=["Todos"] + modulos,
            key="filtro_modulo_historico",
        )

    with col_limpar:
        st.button(
            "🧹 Limpar filtros",
            use_container_width=True,
            key="limpar_filtros_historico",
            on_click=limpar_filtros_historico,
        )

    # ======================================================
    # APLICAÇÃO DOS FILTROS
    # ======================================================

    df_filtrado = df.copy()

    if data_filtro is not None:
        df_filtrado = df_filtrado[
            df_filtrado["_data"].dt.date == data_filtro
        ]

    if usuario_filtro != "Todos":
        df_filtrado = df_filtrado[
            df_filtrado["usuario"] == usuario_filtro
        ]

    if modulo_filtro != "Todos":
        df_filtrado = df_filtrado[
            df_filtrado["modulo"] == modulo_filtro
        ]

    # ======================================================
    # INDICADORES
    # ======================================================

    st.divider()

    st.markdown("### 📊 Dashboard de Atividades")

    total_atividades = len(df_filtrado)

    total_usuarios = df_filtrado["usuario"].nunique()

    total_modulos = df_filtrado["modulo"].nunique()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "📋 Total de atividades",
            f"{total_atividades:,}".replace(",", "."),
        )

    with col2:
        st.metric(
            "👥 Usuários ativos",
            f"{total_usuarios:,}".replace(",", "."),
        )

    with col3:
        st.metric(
            "⚙️ Módulos utilizados",
            f"{total_modulos:,}".replace(",", "."),
        )

    # ======================================================
    # GRÁFICOS
    # ======================================================

    if df_filtrado.empty:

        st.info(
            "Nenhuma atividade encontrada para os filtros selecionados."
        )

    else:

        # Contagem por módulo
        dados_modulos = (
            df_filtrado.groupby("modulo")
            .size()
            .reset_index(name="Quantidade")
            .sort_values("Quantidade", ascending=False)
        )

        # Contagem por usuário e módulo
        dados_usuarios = (
            df_filtrado.groupby(["usuario", "modulo"])
            .size()
            .reset_index(name="Quantidade")
        )

        # Ordenar usuários pelo total de atividades
        ordem_usuarios = (
            dados_usuarios.groupby("usuario")["Quantidade"]
            .sum()
            .sort_values(ascending=True)
            .index.tolist()
        )

        col_grafico1, col_grafico2 = st.columns(2)

        
        # --------------------------------------------------
        # GRÁFICO 1 - ROSCA POR MÓDULO
        # --------------------------------------------------

        with col_grafico1:

            st.markdown("#### Distribuição por módulo")

            dados_modulos = dados_modulos[
                dados_modulos["Quantidade"] > 0
            ].copy()

            grafico_rosca = (
                alt.Chart(dados_modulos)
                .mark_arc(
                    innerRadius=65,
                    outerRadius=115,
                    stroke="white",
                    strokeWidth=2,
                )
                .encode(
                    theta=alt.Theta(
                        field="Quantidade",
                        type="quantitative",
                        stack=True,
                    ),
                    color=alt.Color(
                        field="modulo",
                        type="nominal",
                        title="Módulo",
                        legend=alt.Legend(
                            orient="bottom",
                            title=None,
                        ),
                    ),
                    tooltip=[
                        alt.Tooltip(
                            "modulo:N",
                            title="Módulo",
                        ),
                        alt.Tooltip(
                            "Quantidade:Q",
                            title="Atividades",
                        ),
                    ],
                )
                .properties(
                    height=350,
                )
            )

            st.altair_chart(
                grafico_rosca,
                use_container_width=True,
            )


        # --------------------------------------------------
        # GRÁFICO 2 - USUÁRIOS X MÓDULOS (VERTICAL)
        # --------------------------------------------------

        with col_grafico2:

            st.markdown("#### Atividades por usuário e módulo")

            grafico_usuarios = (
                alt.Chart(dados_usuarios)
                .mark_bar()
                .encode(
                    x=alt.X(
                        "usuario:N",
                        title="Usuário",
                        sort=ordem_usuarios,
                        axis=alt.Axis(
                            labelAngle=-45,
                            labelLimit=150,
                        ),
                    ),
                    y=alt.Y(
                        "Quantidade:Q",
                        title="Quantidade de atividades",
                        stack="zero",
                    ),
                    color=alt.Color(
                        "modulo:N",
                        title="Módulo",
                    ),
                    tooltip=[
                        alt.Tooltip("usuario:N", title="Usuário"),
                        alt.Tooltip("modulo:N", title="Módulo"),
                        alt.Tooltip("Quantidade:Q", title="Atividades"),
                    ],
                )
                .properties(
                    height=380,
                )
            )

            st.altair_chart(
                grafico_usuarios,
                use_container_width=True,
            )

    # ======================================================
    # TABELA DE ATIVIDADES
    # ======================================================

    st.divider()

    st.markdown("### 📑 Detalhamento das Atividades")

    st.caption(
        f"{len(df_filtrado)} atividade(s) encontrada(s)."
    )

    if not df_filtrado.empty:

        df_exibicao = (
            df_filtrado
            .drop(columns=["_data"])
            .rename(
                columns={
                    "data": "Data",
                    "horario": "Horário",
                    "usuario": "Usuário",
                    "modulo": "Módulo",
                    "atividade": "Atividade",
                }
            )
        )

        st.dataframe(
            df_exibicao,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Data": st.column_config.TextColumn(
                    "Data",
                    width="small",
                ),
                "Horário": st.column_config.TextColumn(
                    "Horário",
                    width="small",
                ),
                "Usuário": st.column_config.TextColumn(
                    "Usuário",
                    width="medium",
                ),
                "Módulo": st.column_config.TextColumn(
                    "Módulo",
                    width="medium",
                ),
                "Atividade": st.column_config.TextColumn(
                    "Atividade",
                    width="large",
                ),
            },
        )
