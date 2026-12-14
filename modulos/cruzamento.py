from modulos.utils import ler_csv_grande_via_parquet, padroniza_cpf, tratar_sigrh
from modulos.historico import registrar_atividade
import pandas as pd
import plotly.express as px
import streamlit as st


def _limpar_processamento():
  st.session_state.processado = False
  st.session_state.df_INATIVOS_CIVIL = None
  st.session_state.df_INATIVOS_MILITAR_RP = None
  st.session_state.df_INATIVOS_MILITAR_SEPM = None
  st.session_state.df_INATIVOS_MILITAR_SEDEC = None
  st.session_state.df_PENSIONISTAS = None
  st.session_state.df_PENSAO_CONCEDIDA_SEPM = None
  st.session_state.df_PENSAO_CONCEDIDA_SEDEC = None
  st.session_state.quantitativos = {}


def _limpar_tudo():
  _limpar_processamento()
  st.session_state.upload_id += 1


def _calcula_soma_bruta(df):
  if df is None or df.empty or "VALOR.BRUTO" not in df.columns:
    return 0.0
  v = (
      df["VALOR.BRUTO"]
      .astype(str)
      .str.replace("R$", "", regex=False)
      .str.replace(".", "", regex=False)
      .str.replace(",", ".", regex=False)
      .str.strip()
  )
  return pd.to_numeric(v, errors="coerce").sum()


def _formata_moeda(val):
  return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _convert_df_to_csv(df):
  return df.to_csv(index=False, sep=";", encoding="utf-8-sig").encode(
      "utf-8-sig"
  )


def _preparar_exportacao_inativos(df: pd.DataFrame) -> pd.DataFrame:
  df_exp = df.copy()

  colunas_remover_inativos = [
      "ID_FUNCIONAL_INSTITUIDOR",
      "VINCULO_INSTITUIDOR",
      "NUMPENS",
  ]
  df_exp = df_exp.drop(columns=colunas_remover_inativos, errors="ignore")

  def _limpar_campo(
      nome_coluna: str, remover_virgulas_pontas: bool = False
  ) -> pd.Series:
    if nome_coluna not in df_exp.columns:
      return pd.Series("", index=df_exp.index, dtype="string")
    s = df_exp[nome_coluna].astype("string").fillna("").str.strip()
    s = s.mask(s.str.upper().isin(["NAN", "NONE", "<NA>", "NAT"]), "")
    if remover_virgulas_pontas:
      s = s.str.strip(" ,").str.strip()
    return s

  end = _limpar_campo("ENDERECO", remover_virgulas_pontas=True)
  num = _limpar_campo("NUMERO", remover_virgulas_pontas=True)
  comp = _limpar_campo("COMPLEMENTO.1", remover_virgulas_pontas=True)
  bairro = _limpar_campo("BAIRRO")
  mun = _limpar_campo("MUNICIPIO")
  uf = _limpar_campo("UF")
  cep = _limpar_campo("CEP")

  def _montar_endereco(row) -> str:
    rua_num = ", ".join([p for p in [row["end"], row["num"]] if p])

    if row["comp"]:
      bloco_rua = f"{rua_num}, {row['comp']}" if rua_num else row["comp"]
    else:
      bloco_rua = rua_num

    partes_finais = [
        p for p in [row["bairro"], row["mun"], row["uf"], row["cep"]] if p
    ]

    elementos = []
    if bloco_rua:
      elementos.append(bloco_rua)
    elementos.extend(partes_finais)

    return " - ".join(elementos)

  df_temp = pd.DataFrame({
      "end": end,
      "num": num,
      "comp": comp,
      "bairro": bairro,
      "mun": mun,
      "uf": uf,
      "cep": cep,
  })
  df_exp["ENDERECO_COMPLETO"] = df_temp.apply(_montar_endereco, axis=1)

  colunas_endereco_originais = [
      "ENDERECO",
      "NUMERO",
      "COMPLEMENTO.1",
      "BAIRRO",
      "MUNICIPIO",
      "UF",
      "CEP",
  ]
  df_exp = df_exp.drop(columns=colunas_endereco_originais, errors="ignore")

  return df_exp

def _preparar_exportacao_pensionistas(df: pd.DataFrame) -> pd.DataFrame:
  df_exp = df.copy()

  colunas_remover_pensionistas = [
      "DT.APOSENTADORIA",
  ]
  df_exp = df_exp.drop(columns=colunas_remover_pensionistas, errors="ignore")

  def _limpar_campo(
      nome_coluna: str, remover_virgulas_pontas: bool = False
  ) -> pd.Series:
    if nome_coluna not in df_exp.columns:
      return pd.Series("", index=df_exp.index, dtype="string")
    s = df_exp[nome_coluna].astype("string").fillna("").str.strip()
    s = s.mask(s.str.upper().isin(["NAN", "NONE", "<NA>", "NAT"]), "")
    if remover_virgulas_pontas:
      s = s.str.strip(" ,").str.strip()
    return s

  end = _limpar_campo("ENDERECO", remover_virgulas_pontas=True)
  num = _limpar_campo("NUMERO", remover_virgulas_pontas=True)
  comp = _limpar_campo("COMPLEMENTO.1", remover_virgulas_pontas=True)
  bairro = _limpar_campo("BAIRRO")
  mun = _limpar_campo("MUNICIPIO")
  uf = _limpar_campo("UF")
  cep = _limpar_campo("CEP")

  def _montar_endereco(row) -> str:
    rua_num = ", ".join([p for p in [row["end"], row["num"]] if p])

    if row["comp"]:
      bloco_rua = f"{rua_num}, {row['comp']}" if rua_num else row["comp"]
    else:
      bloco_rua = rua_num

    partes_finais = [
        p for p in [row["bairro"], row["mun"], row["uf"], row["cep"]] if p
    ]

    elementos = []
    if bloco_rua:
      elementos.append(bloco_rua)
    elementos.extend(partes_finais)

    return " - ".join(elementos)

  df_temp = pd.DataFrame({
      "end": end,
      "num": num,
      "comp": comp,
      "bairro": bairro,
      "mun": mun,
      "uf": uf,
      "cep": cep,
  })
  df_exp["ENDERECO_COMPLETO"] = df_temp.apply(_montar_endereco, axis=1)

  colunas_endereco_originais = [
      "ENDERECO",
      "NUMERO",
      "COMPLEMENTO.1",
      "BAIRRO",
      "MUNICIPIO",
      "UF",
      "CEP",
  ]
  df_exp = df_exp.drop(columns=colunas_endereco_originais, errors="ignore")

  return df_exp
def _preparar_exportacao_pensao_concedida(df: pd.DataFrame) -> pd.DataFrame:
  df_exp = df.copy()
  df_exp = df_exp.drop(columns=["DT.APOSENTADORIA"], errors="ignore")

  def _limpar_campo(
      nome_coluna: str, remover_virgulas_pontas: bool = False
  ) -> pd.Series:
    if nome_coluna not in df_exp.columns:
      return pd.Series("", index=df_exp.index, dtype="string")
    s = df_exp[nome_coluna].astype("string").fillna("").str.strip()
    s = s.mask(s.str.upper().isin(["NAN", "NONE", "<NA>", "NAT"]), "")
    if remover_virgulas_pontas:
      s = s.str.strip(" ,").str.strip()
    return s

  end = _limpar_campo("ENDERECO", remover_virgulas_pontas=True)
  num = _limpar_campo("NUMERO", remover_virgulas_pontas=True)
  comp = _limpar_campo("COMPLEMENTO.1", remover_virgulas_pontas=True)
  bairro = _limpar_campo("BAIRRO")
  mun = _limpar_campo("MUNICIPIO")
  uf = _limpar_campo("UF")
  cep = _limpar_campo("CEP")

  def _montar_endereco(row) -> str:
    rua_num = ", ".join([p for p in [row["end"], row["num"]] if p])

    if row["comp"]:
      bloco_rua = f"{rua_num}, {row['comp']}" if rua_num else row["comp"]
    else:
      bloco_rua = rua_num

    partes_finais = [
        p for p in [row["bairro"], row["mun"], row["uf"], row["cep"]] if p
    ]

    elementos = []
    if bloco_rua:
      elementos.append(bloco_rua)
    elementos.extend(partes_finais)

    return " - ".join(elementos)

  df_temp = pd.DataFrame({
      "end": end,
      "num": num,
      "comp": comp,
      "bairro": bairro,
      "mun": mun,
      "uf": uf,
      "cep": cep,
  })
  df_exp["ENDERECO_COMPLETO"] = df_temp.apply(_montar_endereco, axis=1)

  colunas_endereco_originais = [
      "ENDERECO",
      "NUMERO",
      "COMPLEMENTO.1",
      "BAIRRO",
      "MUNICIPIO",
      "UF",
      "CEP",
  ]
  return df_exp.drop(columns=colunas_endereco_originais, errors="ignore")

def render_cruzamento():
  st.title("📊 Cruzamento de Dados Previdenciários")
  st.caption(
      "Cruzamento de Relatórios do SICOPREV e CADPREV com as Bases do SIGRH"
  )
  st.divider()

  uid = st.session_state.upload_id

  # Quadro 1: Relatórios Base (SICOPREV e CADPREV)
  st.markdown(
      '<div class="bloco-secao-titulo">📤 Relatórios Base</div>',
      unsafe_allow_html=True,
  )
  col_base1, col_base2 = st.columns(2)

  with col_base1:
    with st.container(border=True):
      st.markdown(
          '<div class="quadro-titulo">📒 SICOPREV</div>', unsafe_allow_html=True
      )
      st.markdown(
          '<div class="quadro-subtitulo">Relatório de segurados (.xls /'
          " .xlsx)</div>",
          unsafe_allow_html=True,
      )
      file_sicoprev = st.file_uploader(
          "Selecionar arquivo SICOPREV",
          type=["xls", "xlsx"],
          key=f"sicoprev_{uid}",
          label_visibility="collapsed",
      )

  with col_base2:
    with st.container(border=True):
      st.markdown(
          '<div class="quadro-titulo">📒 CADPREV</div>', unsafe_allow_html=True
      )
      st.markdown(
          '<div class="quadro-subtitulo">Base de informações RPPS'
          " (.csv)</div>",
          unsafe_allow_html=True,
      )
      file_cadprev = st.file_uploader(
          "Selecionar arquivo CADPREV",
          type=["csv"],
          key=f"cadprev_{uid}",
          label_visibility="collapsed",
      )

  # Quadro 2: Os 4 arquivos do SIGRH lado a lado (4 colunas)
  st.markdown(
      '<div class="bloco-secao-titulo">📤 Bases do SIGRH</div>',
      unsafe_allow_html=True,
  )
  col_s1, col_s2, col_s3, col_s4 = st.columns(4)

  with col_s1:
    with st.container(border=True):
      st.markdown(
          '<div class="quadro-titulo">🧓 Inativos Civis</div>',
          unsafe_allow_html=True,
      )
      st.markdown(
          '<div class="quadro-subtitulo">SIGRH inativos civis (.csv)</div>',
          unsafe_allow_html=True,
      )
      file_inativos_civil = st.file_uploader(
          "Inativos Civis (.csv)",
          type=["csv"],
          key=f"civil_{uid}",
          label_visibility="collapsed",
      )

  with col_s2:
    with st.container(border=True):
      st.markdown(
          '<div class="quadro-titulo">👮 Inativos Militares</div>',
          unsafe_allow_html=True,
      )
      st.markdown(
          '<div class="quadro-subtitulo">SIGRH militares inativos (.csv)</div>',
          unsafe_allow_html=True,
      )
      file_inativos_militar = st.file_uploader(
          "Inativos Militares (.csv)",
          type=["csv"],
          key=f"militar_{uid}",
          label_visibility="collapsed",
      )

  with col_s3:
    with st.container(border=True):
      st.markdown(
          '<div class="quadro-titulo">☂️ Pensionistas</div>',
          unsafe_allow_html=True,
      )
      st.markdown(
          '<div class="quadro-subtitulo">SIGRH pensionistas gerais (.csv)</div>',
          unsafe_allow_html=True,
      )
      file_pensionistas = st.file_uploader(
          "Pensionistas (.csv)",
          type=["csv"],
          key=f"pensionistas_{uid}",
          label_visibility="collapsed",
      )

  with col_s4:
    with st.container(border=True):
      st.markdown(
          '<div class="quadro-titulo">🛡️ Pensão Concedida</div>',
          unsafe_allow_html=True,
      )
      st.markdown(
          '<div class="quadro-subtitulo">SIGRH pensões concedidas (.csv)</div>',
          unsafe_allow_html=True,
      )
      file_pensao_concedida = st.file_uploader(
          "Pensão Concedida (.csv)",
          type=["csv"],
          key=f"concedida_{uid}",
          label_visibility="collapsed",
      )

  st.divider()

  # Botões Executar, Novo Processamento e Limpar
  col_btn1, col_btn2, col_btn3, _ = st.columns([1.4, 1.4, 1.2, 3])

  with col_btn1:
    executar_clicado = st.button(
        "🚀 Executar Processamento",
        type="primary",
        disabled=st.session_state.processado,
        use_container_width=True,
    )

  with col_btn2:
    if st.button(
        "🔄 Novo Processamento", type="secondary", use_container_width=True
    ):
      _limpar_processamento()
      st.rerun()

  with col_btn3:
    if st.button("🧹 Limpar Tudo", type="secondary", use_container_width=True):
      _limpar_tudo()
      st.rerun()

  if not st.session_state.processado:
    if executar_clicado:
      arquivos_faltantes = []
      if not file_sicoprev:
        arquivos_faltantes.append("SICOPREV")
      if not file_cadprev:
        arquivos_faltantes.append("CADPREV")
      if not file_inativos_civil:
        arquivos_faltantes.append("Inativos Civis")
      if not file_inativos_militar:
        arquivos_faltantes.append("Inativos Militares")
      if not file_pensionistas:
        arquivos_faltantes.append("Pensionistas")
      if not file_pensao_concedida:
        arquivos_faltantes.append("Pensão Concedida")

      if arquivos_faltantes:
        st.error(
            "⚠️ Por favor, envie todos os arquivos obrigatórios. Faltando:"
            f" {', '.join(arquivos_faltantes)}"
        )
      else:
        progress_bar = st.progress(0)
        status_text = st.empty()

        try:
          status_text.text("Lendo relatórios SICOPREV e CADPREV...")
          progress_bar.progress(10)
          df_sicoprev = pd.read_excel(file_sicoprev)
          df_cadprev = pd.read_csv(
              file_cadprev, sep=";", dtype={"CPF": "string"}
          )

          df_sicoprev["CPF"] = padroniza_cpf(df_sicoprev["CPF Segurado"])
          df_cadprev["CPF"] = padroniza_cpf(df_cadprev["CPF"])

          df_cadprev["Data de Nascimento"] = pd.to_datetime(
              df_cadprev["Data de Nascimento"],
              format="%d/%m/%Y",
              errors="coerce",
          )
          df_cadprev["Óbito"] = pd.to_datetime(
              df_cadprev["Óbito"], format="%d/%m/%Y %H:%M:%S", errors="coerce"
          )

          colunas_cadprev = [
              "CPF",
              "Nome",
              "Data de Nascimento",
              "Óbito",
              "Situação",
          ]
          df_cadprev = df_cadprev[colunas_cadprev].copy()

          # Passo 1: Anti-Esquerda (CADPREV - SICOPREV)
          df_sem_duplicados = df_sicoprev.drop_duplicates(
              subset=["CPF"], keep="first"
          ).copy()
          df_filtrado = df_cadprev[
              ~df_cadprev["CPF"].isin(df_sem_duplicados["CPF"])
          ].copy()

          colunas_sigrh = [
              "ID.FUNCIONAL",
              "VINCULO",
              "NOME.SECRETARIA",
              "CPF",
              "VALOR.BRUTO",
              "ENDERECO",
              "NUMERO",
              "COMPLEMENTO.1",
              "BAIRRO",
              "MUNICIPIO",
              "UF",
              "CEP",
              "ORIGEM_SIGRH",
              "ID_FUNCIONAL_INSTITUIDOR",
              "VINCULO_INSTITUIDOR",
              "NUMPENS",
              "DT.APOSENTADORIA",
          ]

          colunas_civil = [
              "ID.FUNCIONAL",
              "VINCULO",
              "NOME.SECRETARIA",
              "CPF",
              "VALOR.BRUTO",
              "ENDERECO",
              "NUMERO",
              "COMPLEMENTO.1",
              "BAIRRO",
              "MUNICIPIO",
              "UF",
              "CEP",
          ]

          colunas_militar = [
              "ID.FUNCIONAL",
              "VINCULO",
              "NOME.SECRETARIA",
              "CPF",
              "VALOR.BRUTO",
              "ENDERECO",
              "NUMERO",
              "COMPLEMENTO.1",
              "BAIRRO",
              "MUNICIPIO",
              "UF",
              "CEP",
              "DT.APOSENTADORIA",
          ]

          # Passo 2: Cada base do SIGRH é cruzada com o CADPREV filtrado
          status_text.text("Processando e cruzando: Inativos Civis...")
          progress_bar.progress(30)
          df_inativosCivil_raw = ler_csv_grande_via_parquet(
              file_inativos_civil, sep=";", usecols=colunas_civil
          )
          df_inativosCivil_sigrh = tratar_sigrh(
              df_inativosCivil_raw, "INATIVOS CIVIL", colunas_sigrh
          )
          st.session_state.df_INATIVOS_CIVIL = (
              df_filtrado.merge(
                  df_inativosCivil_sigrh,
                  on="CPF",
                  how="left",
                  validate="many_to_one",
              )
              .drop(columns=["_merge"], errors="ignore")
              .copy()
          )

          status_text.text("Processando e cruzando: Inativos Militares...")
          progress_bar.progress(50)
          df_inativosMilitar_raw = ler_csv_grande_via_parquet(
              file_inativos_militar, sep=";", usecols=colunas_militar
          )
          df_inativosMilitar_sigrh = tratar_sigrh(
              df_inativosMilitar_raw, "INATIVOS MILITAR", colunas_sigrh
          )
          df_militares_cruzado = (
              df_filtrado.merge(
                  df_inativosMilitar_sigrh,
                  on="CPF",
                  how="left",
                  validate="many_to_one",
              )
              .drop(columns=["_merge"], errors="ignore")
              .copy()
          )

          # Regra de data de aposentadoria para inativos militares
          if "DT.APOSENTADORIA" in df_militares_cruzado.columns:
            dt_apos = pd.to_datetime(
                df_militares_cruzado["DT.APOSENTADORIA"],
                format="%d/%m/%Y",
                errors="coerce",
            )
          else:
            dt_apos = pd.Series(pd.NaT, index=df_militares_cruzado.index)

          corte_data = pd.to_datetime("2022-01-01")
          secretaria_mil = (
              df_militares_cruzado["NOME.SECRETARIA"]
              .astype("string")
              .str.strip()
              .str.upper()
          )

          st.session_state.df_INATIVOS_MILITAR_RP = df_militares_cruzado[
              dt_apos < corte_data
          ].copy()
          df_mil_orgaos = df_militares_cruzado[dt_apos >= corte_data].copy()
          st.session_state.df_INATIVOS_MILITAR_SEPM = df_mil_orgaos[
              secretaria_mil.str.contains("SEPM", na=False)
          ].copy()
          st.session_state.df_INATIVOS_MILITAR_SEDEC = df_mil_orgaos[
              secretaria_mil.str.contains("SEDEC", na=False)
          ].copy()

          cols_pensionista = [
              "ID.FUNCIONAL",
              "VINCULO",
              "CPF",
              "VL_BRUTO",
              "LOGRADOURO",
              "NR_LOGRADOURO",
              "COMPLEMENTO_LOGRADOURO",
              "BAIRRO_LOGRADOURO",
              "CIDADE_LOGRADOURO",
              "UF_LOGRADOURO",
              "CEP_LOGRADOURO",
              "VINCULO_INSTITUIDOR",
              "DS_SECRETARIA_INSTITUIDOR",
              "DS_EMPRESA_INSTITUIDOR",
              "ID_FUNCIONAL_INSTITUIDOR",
              "NUMPENS",
          ]
          status_text.text("Processando e cruzando: Pensionistas...")
          progress_bar.progress(70)
          df_Pensionista_raw = ler_csv_grande_via_parquet(
              file_pensionistas, sep=";", usecols=cols_pensionista
          )
          if df_Pensionista_raw is not None:
            df_Pensionista_raw = df_Pensionista_raw.rename(
                columns={
                    "DS_SECRETARIA_INSTITUIDOR": "NOME.SECRETARIA",
                    "VL_BRUTO": "VALOR.BRUTO",
                    "LOGRADOURO": "ENDERECO",
                    "NR_LOGRADOURO": "NUMERO",
                    "COMPLEMENTO_LOGRADOURO": "COMPLEMENTO.1",
                    "BAIRRO_LOGRADOURO": "BAIRRO",
                    "CIDADE_LOGRADOURO": "MUNICIPIO",
                    "UF_LOGRADOURO": "UF",
                    "CEP_LOGRADOURO": "CEP",
                }
            )
            if "DS_EMPRESA_INSTITUIDOR" in df_Pensionista_raw.columns:
              if "NOME.SECRETARIA" not in df_Pensionista_raw.columns:
                df_Pensionista_raw["NOME.SECRETARIA"] = pd.NA
              df_Pensionista_raw["NOME.SECRETARIA"] = (
                  df_Pensionista_raw["NOME.SECRETARIA"]
                  .astype("string")
                  .str.strip()
              )
              df_Pensionista_raw["DS_EMPRESA_INSTITUIDOR"] = (
                  df_Pensionista_raw["DS_EMPRESA_INSTITUIDOR"]
                  .astype("string")
                  .str.strip()
              )
              df_Pensionista_raw["NOME.SECRETARIA"] = df_Pensionista_raw[
                  "NOME.SECRETARIA"
              ].mask(
                  df_Pensionista_raw["NOME.SECRETARIA"].eq("")
                  | df_Pensionista_raw["NOME.SECRETARIA"].isna(),
                  df_Pensionista_raw["DS_EMPRESA_INSTITUIDOR"],
              )

          df_Pensionista_sigrh = tratar_sigrh(
              df_Pensionista_raw, "PENSIONISTAS", colunas_sigrh
          )
          st.session_state.df_PENSIONISTAS = (
              df_filtrado.merge(
                  df_Pensionista_sigrh,
                  on="CPF",
                  how="left",
                  validate="many_to_one",
              )
              .drop(columns=["_merge"], errors="ignore")
              .copy()
          )

          cols_concedida = [
              "ID FUNCIONAL",
              "VINCULO",
              "CPF",
              "VL_BRUTO",
              "LOGRADOURO",
              "NR_LOGRADOURO",
              "COMPLEMENTO_LOGRADOURO",
              "BAIRRO_LOGRADOURO",
              "CIDADE_LOGRADOURO",
              "UF_LOGRADOURO",
              "CEP_LOGRADOURO",
              "VINCULO_INSTITUIDOR",
              "DS_SECRETARIA_INSTITUIDOR",
              "DS_EMPRESA_INSTITUIDOR",
              "TIPOPENS",
              "NUMPENS",
          ]
          status_text.text("Processando e cruzando: Pensão Concedida...")
          progress_bar.progress(85)
          df_Pensao_Concedida_raw = ler_csv_grande_via_parquet(
              file_pensao_concedida, sep="|", usecols=cols_concedida
          )
          if df_Pensao_Concedida_raw is not None:
            if "TIPOPENS" in df_Pensao_Concedida_raw.columns:
              tipo_pensao = (
                  df_Pensao_Concedida_raw["TIPOPENS"]
                  .astype("string")
                  .str.strip()
                  .str.upper()
              )
              df_Pensao_Concedida_raw = df_Pensao_Concedida_raw[
                  ~tipo_pensao.str.contains("ESP", na=False)
              ].copy()

            df_Pensao_Concedida_raw = df_Pensao_Concedida_raw.rename(
                columns={
                    "ID FUNCIONAL": "ID.FUNCIONAL",
                    "DS_SECRETARIA_INSTITUIDOR": "NOME.SECRETARIA",
                    "VL_BRUTO": "VALOR.BRUTO",
                    "LOGRADOURO": "ENDERECO",
                    "NR_LOGRADOURO": "NUMERO",
                    "COMPLEMENTO_LOGRADOURO": "COMPLEMENTO.1",
                    "BAIRRO_LOGRADOURO": "BAIRRO",
                    "CIDADE_LOGRADOURO": "MUNICIPIO",
                    "UF_LOGRADOURO": "UF",
                    "CEP_LOGRADOURO": "CEP",
                }
            )
            # Converte o valor para o padrão BR (0.000,00)
            if "VALOR.BRUTO" in df_Pensao_Concedida_raw.columns:

              def formata_para_br(val):
                if pd.isna(val):
                  return pd.NA
                texto = (
                    str(val).replace("R$", "").replace("\u00a0", "").strip()
                )
                if not texto:
                  return pd.NA
                # Se já estiver no formato BR (tem vírgula), mantém
                if "," in texto:
                  return texto
                # Converte ponto decimal (ex.: 1234.56) para float e formata em 0.000,00
                numero = pd.to_numeric(texto, errors="coerce")
                if pd.isna(numero):
                  return texto
                return (
                    f"{numero:,.2f}".replace(",", "X")
                    .replace(".", ",")
                    .replace("X", ".")
                )

              df_Pensao_Concedida_raw["VALOR.BRUTO"] = df_Pensao_Concedida_raw[
                  "VALOR.BRUTO"
              ].apply(formata_para_br)
            if "DS_EMPRESA_INSTITUIDOR" in df_Pensao_Concedida_raw.columns:
              if "NOME.SECRETARIA" not in df_Pensao_Concedida_raw.columns:
                df_Pensao_Concedida_raw["NOME.SECRETARIA"] = pd.NA
              df_Pensao_Concedida_raw["NOME.SECRETARIA"] = (
                  df_Pensao_Concedida_raw["NOME.SECRETARIA"]
                  .astype("string")
                  .str.strip()
              )
              df_Pensao_Concedida_raw["DS_EMPRESA_INSTITUIDOR"] = (
                  df_Pensao_Concedida_raw["DS_EMPRESA_INSTITUIDOR"]
                  .astype("string")
                  .str.strip()
              )
              df_Pensao_Concedida_raw["NOME.SECRETARIA"] = (
                  df_Pensao_Concedida_raw["NOME.SECRETARIA"].mask(
                      df_Pensao_Concedida_raw["NOME.SECRETARIA"].eq("")
                      | df_Pensao_Concedida_raw["NOME.SECRETARIA"].isna(),
                      df_Pensao_Concedida_raw["DS_EMPRESA_INSTITUIDOR"],
                  )
              )

          df_Pensao_Concedida_sigrh = tratar_sigrh(
              df_Pensao_Concedida_raw, "PENSAO ESPECIAL", colunas_sigrh
          )
          df_pensao_conc_cruzado = (
              df_filtrado.merge(
                  df_Pensao_Concedida_sigrh,
                  on="CPF",
                  how="left",
                  validate="many_to_one",
              )
              .drop(columns=["_merge"], errors="ignore")
              .copy()
          )

          secretaria_pc = (
              df_pensao_conc_cruzado["NOME.SECRETARIA"]
              .astype("string")
              .str.strip()
              .str.upper()
          )
          st.session_state.df_PENSAO_CONCEDIDA_SEPM = df_pensao_conc_cruzado[
              secretaria_pc.str.contains("SEPM", na=False)
          ].copy()
          st.session_state.df_PENSAO_CONCEDIDA_SEDEC = df_pensao_conc_cruzado[
              secretaria_pc.str.contains("SEDEC", na=False)
          ].copy()

          # Contagens para os indicadores
          st.session_state.quantitativos = {
              "cadprev_filtrado": len(df_filtrado),
              "inativos_civil": len(
                  st.session_state.df_INATIVOS_CIVIL[
                      st.session_state.df_INATIVOS_CIVIL["ORIGEM_SIGRH"].notna()
                  ]
              ),
              "militar_rp": len(
                  st.session_state.df_INATIVOS_MILITAR_RP[
                      st.session_state.df_INATIVOS_MILITAR_RP[
                          "ORIGEM_SIGRH"
                      ].notna()
                  ]
              ),
              "militar_sepm": len(
                  st.session_state.df_INATIVOS_MILITAR_SEPM[
                      st.session_state.df_INATIVOS_MILITAR_SEPM[
                          "ORIGEM_SIGRH"
                      ].notna()
                  ]
              ),
              "militar_sedec": len(
                  st.session_state.df_INATIVOS_MILITAR_SEDEC[
                      st.session_state.df_INATIVOS_MILITAR_SEDEC[
                          "ORIGEM_SIGRH"
                      ].notna()
                  ]
              ),
              "pensionistas": len(
                  st.session_state.df_PENSIONISTAS[
                      st.session_state.df_PENSIONISTAS["ORIGEM_SIGRH"].notna()
                  ]
              ),
              "pensao_conc_sepm": len(
                  st.session_state.df_PENSAO_CONCEDIDA_SEPM[
                      st.session_state.df_PENSAO_CONCEDIDA_SEPM[
                          "ORIGEM_SIGRH"
                      ].notna()
                  ]
              ),
              "pensao_conc_sedec": len(
                  st.session_state.df_PENSAO_CONCEDIDA_SEDEC[
                      st.session_state.df_PENSAO_CONCEDIDA_SEDEC[
                          "ORIGEM_SIGRH"
                      ].notna()
                  ]
              ),
          }

          progress_bar.progress(100)
          status_text.text("Processamento concluído com sucesso!")

          st.session_state.processado = True
          registrar_atividade(
            usuario=st.session_state.usuario_logado,
            modulo="Cruzamento Previdenciário",
            atividade="Processamento de cruzamento de óbitos",
        )
          st.rerun()

        except Exception as e:
          st.error(f"❌ Ocorreu um erro durante o processamento: {e}")
    else:
      st.info(
          "📤 Envie os relatórios dos sistmas e as 4 bases do SIGRH nos quadros"
          " acima, depois clique em **Executar Processamento**."
      )

  # Resultados e Dashboard
  if st.session_state.processado:
    st.success("✅ Processamento concluído com sucesso!")

    st.divider()
    st.subheader("📈 Indicadores e Impacto Financeiro")

    q = st.session_state.quantitativos

    total_registros_localizados = (
        q["inativos_civil"]
        + q["militar_rp"]
        + q["militar_sepm"]
        + q["militar_sedec"]
        + q["pensionistas"]
        + q["pensao_conc_sepm"]
        + q["pensao_conc_sedec"]
    )

    dfs_totais = [
        st.session_state.df_INATIVOS_CIVIL[
            st.session_state.df_INATIVOS_CIVIL["ORIGEM_SIGRH"].notna()
        ],
        st.session_state.df_INATIVOS_MILITAR_RP[
            st.session_state.df_INATIVOS_MILITAR_RP["ORIGEM_SIGRH"].notna()
        ],
        st.session_state.df_INATIVOS_MILITAR_SEPM[
            st.session_state.df_INATIVOS_MILITAR_SEPM["ORIGEM_SIGRH"].notna()
        ],
        st.session_state.df_INATIVOS_MILITAR_SEDEC[
            st.session_state.df_INATIVOS_MILITAR_SEDEC["ORIGEM_SIGRH"].notna()
        ],
        st.session_state.df_PENSIONISTAS[
            st.session_state.df_PENSIONISTAS["ORIGEM_SIGRH"].notna()
        ],
        st.session_state.df_PENSAO_CONCEDIDA_SEPM[
            st.session_state.df_PENSAO_CONCEDIDA_SEPM["ORIGEM_SIGRH"].notna()
        ],
        st.session_state.df_PENSAO_CONCEDIDA_SEDEC[
            st.session_state.df_PENSAO_CONCEDIDA_SEDEC["ORIGEM_SIGRH"].notna()
        ],
    ]
    valor_total_geral = sum(_calcula_soma_bruta(d) for d in dfs_totais)

    # Indicadores
    card1, card2, card3 = st.columns(3)
    with card1:
      st.metric("CPFs Processados (CADPREV)", f"{q['cadprev_filtrado']:,}")
    with card2:
      st.metric("Registros Localizados", f"{total_registros_localizados:,}")
    with card3:
      st.metric(
          "Impacto Financeiro Total",
          _formata_moeda(valor_total_geral),
          help="Estimativa desconsiderando possíveis reversões",
      )
      st.caption("Estimativa desconsiderando possíveis reversões")

    st.divider()

    # Tabela Resumo
    dados_resumo = [
        {
            "Categoria": "Inativos Civis",
            "Quantidade": q["inativos_civil"],
            "Valor Bruto (R$)": _calcula_soma_bruta(dfs_totais[0]),
        },
        {
            "Categoria": "Inativos Militares RP (< 2022)",
            "Quantidade": q["militar_rp"],
            "Valor Bruto (R$)": _calcula_soma_bruta(dfs_totais[1]),
        },
        {
            "Categoria": "Inativos Militares SEPM",
            "Quantidade": q["militar_sepm"],
            "Valor Bruto (R$)": _calcula_soma_bruta(dfs_totais[2]),
        },
        {
            "Categoria": "Inativos Militares SEDEC (Bombeiros)",
            "Quantidade": q["militar_sedec"],
            "Valor Bruto (R$)": _calcula_soma_bruta(dfs_totais[3]),
        },
        {
            "Categoria": "Pensionistas (Geral)",
            "Quantidade": q["pensionistas"],
            "Valor Bruto (R$)": _calcula_soma_bruta(dfs_totais[4]),
        },
        {
            "Categoria": "Pensão Concedida SEPM",
            "Quantidade": q["pensao_conc_sepm"],
            "Valor Bruto (R$)": _calcula_soma_bruta(dfs_totais[5]),
        },
        {
            "Categoria": "Pensão Concedida SEDEC (Bombeiros)",
            "Quantidade": q["pensao_conc_sedec"],
            "Valor Bruto (R$)": _calcula_soma_bruta(dfs_totais[6]),
        },
    ]

    df_resumo_tabela = pd.DataFrame(dados_resumo)
    df_resumo_tabela["Valor Bruto (R$)"] = df_resumo_tabela[
        "Valor Bruto (R$)"
    ].apply(_formata_moeda)

    st.dataframe(df_resumo_tabela, use_container_width=True, hide_index=True)

    st.divider()

    categorias_unicas = [
        "Inativos Civis",
        "Inativos Militares RP (< 2022)",
        "Inativos Militares SEPM",
        "Inativos Militares SEDEC (Bombeiros)",
        "Pensionistas (Geral)",
        "Pensão Concedida SEPM",
        "Pensão Concedida SEDEC (Bombeiros)",
    ]

    color_map = {
        cat: px.colors.qualitative.Prism[i % len(px.colors.qualitative.Prism)]
        for i, cat in enumerate(categorias_unicas)
    }

    col_graf1, col_graf2 = st.columns(2)

    with col_graf1:
      with st.container(border=True):
        st.markdown("📋 **Distribuição por Quantidade**")
        df_graf_pizza = pd.DataFrame(dados_resumo)
        fig_donut = px.pie(
            df_graf_pizza,
            names="Categoria",
            values="Quantidade",
            hole=0.4,
            color="Categoria",
            color_discrete_map=color_map,
        )
        fig_donut.update_traces(textposition="outside", textinfo="percent")
        fig_donut.update_layout(
            margin=dict(t=20, b=20, l=20, r=20), height=380, showlegend=True
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with col_graf2:
      with st.container(border=True):
        st.markdown("💰 **Impacto Financeiro (Valor Bruto)**")

        fig_bar = px.bar(
            df_graf_pizza,
            x="Categoria",
            y="Valor Bruto (R$)",
            color="Categoria",
            color_discrete_map=color_map,
        )

        fig_bar.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=380,
            showlegend=False,
            xaxis_tickangle=-25,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.divider()

    st.subheader("💾 Baixar Planilhas Resultantes")

    col_d1, col_d2, col_d3 = st.columns(3)

    with col_d1:
      with st.container(border=True):
        st.markdown("##### 🧓 Inativos")

        partes_inativos_rp = []
        if (
            st.session_state.df_INATIVOS_CIVIL is not None
            and not st.session_state.df_INATIVOS_CIVIL.empty
        ):
          df_civ_exp = st.session_state.df_INATIVOS_CIVIL[
              st.session_state.df_INATIVOS_CIVIL["ORIGEM_SIGRH"].notna()
          ]
          if not df_civ_exp.empty:
            partes_inativos_rp.append(df_civ_exp)

        if (
            st.session_state.df_INATIVOS_MILITAR_RP is not None
            and not st.session_state.df_INATIVOS_MILITAR_RP.empty
        ):
          df_mil_rp_exp = st.session_state.df_INATIVOS_MILITAR_RP[
              st.session_state.df_INATIVOS_MILITAR_RP["ORIGEM_SIGRH"].notna()
          ]
          if not df_mil_rp_exp.empty:
            partes_inativos_rp.append(df_mil_rp_exp)

        if partes_inativos_rp:
          df_inativos_rp_unificado = pd.concat(
              partes_inativos_rp, ignore_index=True
          )
          df_inativos_rp_exportacao = _preparar_exportacao_inativos(
              df_inativos_rp_unificado
          )
          st.download_button(
              "Inativos Civis + Militar RP",
              data=_convert_df_to_csv(df_inativos_rp_exportacao),
              file_name="inativos_civil_e_militar_rp.csv",
              mime="text/csv",
              use_container_width=True,
          )

        if (
            st.session_state.df_INATIVOS_MILITAR_SEPM is not None
            and not st.session_state.df_INATIVOS_MILITAR_SEPM.empty
        ):
          df_sepm_exp = _preparar_exportacao_inativos(
              st.session_state.df_INATIVOS_MILITAR_SEPM[
                  st.session_state.df_INATIVOS_MILITAR_SEPM[
                      "ORIGEM_SIGRH"
                  ].notna()
              ]
          )
          st.download_button(
              "Inativos Militar SEPM",
              data=_convert_df_to_csv(df_sepm_exp),
              file_name="inativos_militar_sepm.csv",
              mime="text/csv",
              use_container_width=True,
          )
        if (
            st.session_state.df_INATIVOS_MILITAR_SEDEC is not None
            and not st.session_state.df_INATIVOS_MILITAR_SEDEC.empty
        ):
          df_sedec_exp = _preparar_exportacao_inativos(
              st.session_state.df_INATIVOS_MILITAR_SEDEC[
                  st.session_state.df_INATIVOS_MILITAR_SEDEC[
                      "ORIGEM_SIGRH"
                  ].notna()
              ]
          )
          st.download_button(
              "Inativos Militar SEDEC",
              data=_convert_df_to_csv(df_sedec_exp),
              file_name="inativos_militar_sedec.csv",
              mime="text/csv",
              use_container_width=True,
          )
    with col_d2:
      with st.container(border=True):
        st.markdown("##### ☂️ Pensionistas")
        if (
            st.session_state.df_PENSIONISTAS is not None
            and not st.session_state.df_PENSIONISTAS.empty
        ):
          df_pens_exp = _preparar_exportacao_pensionistas(
              st.session_state.df_PENSIONISTAS[
                  st.session_state.df_PENSIONISTAS["ORIGEM_SIGRH"].notna()
              ]
          )
          st.download_button(
              "Pensionistas",
              data=_convert_df_to_csv(df_pens_exp),
              file_name="pensionistas.csv",
              mime="text/csv",
              use_container_width=True,
          )

    with col_d3:
      with st.container(border=True):
        st.markdown("##### 🛡️ Pensão Concedida")
        if (
            st.session_state.df_PENSAO_CONCEDIDA_SEPM is not None
            and not st.session_state.df_PENSAO_CONCEDIDA_SEPM.empty
        ):
          df_pc_sepm_exp = _preparar_exportacao_pensao_concedida(
              st.session_state.df_PENSAO_CONCEDIDA_SEPM[
                  st.session_state.df_PENSAO_CONCEDIDA_SEPM[
                      "ORIGEM_SIGRH"
                  ].notna()
              ]
          )
          st.download_button(
              "Pensão Concedida SEPM",
              data=_convert_df_to_csv(df_pc_sepm_exp),
              file_name="pensao_concedida_sepm.csv",
              mime="text/csv",
              use_container_width=True,
          )
        if (
            st.session_state.df_PENSAO_CONCEDIDA_SEDEC is not None
            and not st.session_state.df_PENSAO_CONCEDIDA_SEDEC.empty
        ):
          df_pc_sedec_exp = _preparar_exportacao_pensao_concedida(
              st.session_state.df_PENSAO_CONCEDIDA_SEDEC[
                  st.session_state.df_PENSAO_CONCEDIDA_SEDEC[
                      "ORIGEM_SIGRH"
                  ].notna()
              ]
          )
          st.download_button(
              "Pensão Concedida SEDEC",
              data=_convert_df_to_csv(df_pc_sedec_exp),
              file_name="pensao_concedida_sedec.csv",
              mime="text/csv",
              use_container_width=True,
          )