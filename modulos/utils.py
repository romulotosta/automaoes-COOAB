from datetime import datetime
import io
import json
import os
import re
import pandas as pd


def padroniza_cpf(coluna):
  cpf = coluna.astype("string").str.strip().str.replace(r"\D", "", regex=True)
  cpf = cpf.mask(cpf.eq(""))
  return cpf.str.zfill(11)


def ler_csv_grande_via_parquet(
    uploaded_file, sep=";", encoding="latin1", usecols=None
):
  if uploaded_file is None:
    return None

  try:
    uploaded_file.seek(0)
    sample = pd.read_csv(
        uploaded_file, sep=sep, encoding=encoding, nrows=5, low_memory=False
    )
    uploaded_file.seek(0)

    cols_validas = (
        [c for c in usecols if c in sample.columns] if usecols else None
    )

    df = pd.read_csv(
        uploaded_file,
        sep=sep,
        encoding=encoding,
        usecols=cols_validas,
        dtype=str,
        low_memory=True,
    )

    parquet_buffer = io.BytesIO()
    df.to_parquet(parquet_buffer, index=False, engine="pyarrow")
    parquet_buffer.seek(0)

    return pd.read_parquet(parquet_buffer, engine="pyarrow")
  except Exception:
    return None


def tratar_sigrh(df, origem, colunas_sigrh):
  if df is None or df.empty:
    return pd.DataFrame(columns=colunas_sigrh)

  df = df.copy()
  df["CPF"] = padroniza_cpf(df["CPF"])

  if "NOME.SECRETARIA" in df.columns:
    df["NOME.SECRETARIA"] = (
        df["NOME.SECRETARIA"].astype("string").str.strip().str.upper()
    )

  for coluna in [
      "ID.FUNCIONAL",
      "VINCULO",
      "VINCULO_INSTITUIDOR",
      "CEP",
      "ID_FUNCIONAL_INSTITUIDOR",
      "NUMPENS",
  ]:
    if coluna in df.columns:
      df[coluna] = df[coluna].astype("string").str.strip()

  df["ORIGEM_SIGRH"] = origem
  df = df[df["CPF"].str.fullmatch(r"\d{11}", na=False)].copy()

  # Remover duplicadas
  df = df.drop_duplicates(subset=["CPF"], keep="first").copy()

  for col in colunas_sigrh:
    if col not in df.columns:
      df[col] = pd.NA

  return df[colunas_sigrh]


# --- HELPER DE VELOCIDADE SIRC ---
def formatar_numero_br(valor):
  try:
    return f"{int(valor):,}".replace(",", ".")
  except (TypeError, ValueError):
    return "0"


def limpar_cpf_sirc(valor):
  if not valor or pd.isna(valor):
    return ""
  cpf_limpo = re.sub(r"\D", "", str(valor)).strip()
  return cpf_limpo.zfill(11) if cpf_limpo else ""


def formatar_data_sirc(valor):
  if not valor or pd.isna(valor):
    return ""
  val_str = str(valor).strip().split(" ")[0]
  if not val_str:
    return ""
  for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
    try:
      return datetime.strptime(val_str, fmt).strftime("%d/%m/%Y")
    except ValueError:
      continue
  return val_str


def detectar_separador_sirc(uploaded_file, padrao=";"):
  try:
    uploaded_file.seek(0)
    primeira_linha = uploaded_file.readline().decode("latin-1", errors="ignore")
    uploaded_file.seek(0)
    if "|" in primeira_linha:
      return "|"
    if ";" in primeira_linha:
      return ";"
  except Exception:
    pass
  uploaded_file.seek(0)
  return padrao


def _encontrar_coluna(colunas_chunk, candidatos):
  for cand in candidatos:
    if cand in colunas_chunk:
      return cand
  return None


def deduplicar_registros_sirc(registros):
  cpfs_vistos = set()
  unicos = []
  for reg in registros:
    cpf = reg.get("cpf", "")
    if cpf:
      if cpf in cpfs_vistos:
        continue
      cpfs_vistos.add(cpf)
    unicos.append(reg)
  return unicos


def salvar_lotes_json_sirc(
    registros, pasta_sirc, prefixo_arquivo, tamanho_lote=320000
):
  arquivos_gerados = []
  if not registros:
    return arquivos_gerados

  partes = [
      registros[i : i + tamanho_lote]
      for i in range(0, len(registros), tamanho_lote)
  ]
  for idx, parte in enumerate(partes, 1):
    nome_arquivo = f"{prefixo_arquivo}_lote_{idx}.json"
    caminho_arquivo = os.path.join(pasta_sirc, nome_arquivo)
    with open(caminho_arquivo, "w", encoding="utf-8") as f:
      json.dump(parte, f, ensure_ascii=False, indent=2)
    arquivos_gerados.append(nome_arquivo)
  return arquivos_gerados


def registrar_resultado_base_sirc(
    nome_base, registros_brutos, pasta_sirc, prefixo_arquivo
):
  registros_unicos = deduplicar_registros_sirc(registros_brutos)
  total_final = len(registros_unicos)
  arquivos = salvar_lotes_json_sirc(registros_unicos, pasta_sirc, prefixo_arquivo)

  info_base = {
      "base": nome_base,
      "quantidade": total_final,
      "lotes": len(arquivos),
      "arquivos": arquivos,
  }
  return arquivos, info_base


def ler_chunks_csv_sirc(uploaded_file, separador, chunksize=100000):
  uploaded_file.seek(0)
  return pd.read_csv(
      uploaded_file,
      sep=separador,
      chunksize=chunksize,
      dtype=str,
      low_memory=False,
      encoding="latin-1",
      on_bad_lines="skip",
  )


def processar_inativos_sirc(uploaded_file, pasta_sirc, subtipo_inativo):
  sep = detectar_separador_sirc(uploaded_file, padrao=";")
  chunks = ler_chunks_csv_sirc(uploaded_file, separador=sep)

  inativos_civil = []
  inativos_militar_rp = []
  inativos_militar_sepm = []
  inativos_militar_sedec = []
  corte_data = datetime(2022, 1, 1)

  for chunk in chunks:
    chunk.columns = [str(c).strip().upper() for c in chunk.columns]
    cols = chunk.columns

    col_nome = _encontrar_coluna(
        cols, ["NOME.SERVIDOR", "NOME_SERVIDOR", "NOME", "NM_BENEFICIARIO"]
    )
    col_dtnasc = _encontrar_coluna(
        cols, ["DT.NASC", "DT_NASC", "DATA.NASCIMENTO", "DT_NASCIMENTO"]
    )
    col_cpf = _encontrar_coluna(cols, ["CPF", "NU_CPF"])
    col_mae = _encontrar_coluna(
        cols, ["NOME.DA.MAE", "NOME_DA_MAE", "NM_MAE", "MAE"]
    )
    col_pai = _encontrar_coluna(
        cols, ["NOME.DO.PAI", "NOME_DO_PAI", "NM_PAI", "PAI"]
    )
    col_dtapos = _encontrar_coluna(
        cols, ["DT.APOSENTADORIA", "DT_APOSENTADORIA", "DATA.APOSENTADORIA"]
    )
    col_sec = _encontrar_coluna(
        cols, ["NOME.SECRETARIA", "NOME_SECRETARIA", "SECRETARIA"]
    )

    # Converter para dicionários em lote (muito mais rápido que .iterrows())
    dict_records = chunk.to_dict("records")

    for row in dict_records:
      nome_raw = str(row[col_nome]).strip() if col_nome and row[col_nome] else ""
      cpf_raw = str(row[col_cpf]).strip() if col_cpf and row[col_cpf] else ""

      cpf = limpar_cpf_sirc(cpf_raw)
      nome = nome_raw[:100] if nome_raw and nome_raw.lower() != "nan" else ""

      if not (nome or cpf):
        continue

      dt_nasc = (
          formatar_data_sirc(row[col_dtnasc])
          if col_dtnasc and row[col_dtnasc]
          else ""
      )
      nm_fil1_raw = str(row[col_mae]).strip() if col_mae and row[col_mae] else ""
      nm_fil2_raw = str(row[col_pai]).strip() if col_pai and row[col_pai] else ""

      reg = {
          "nome": nome,
          "dtNasc": dt_nasc,
          "cpf": cpf,
          "codIbgeMuniNasc": "",
          "nmFil1": (
              nm_fil1_raw[:100]
              if nm_fil1_raw and nm_fil1_raw.lower() != "nan"
              else ""
          ),
          "nmFil2": (
              nm_fil2_raw[:100]
              if nm_fil2_raw and nm_fil2_raw.lower() != "nan"
              else ""
          ),
          "tipoDoc": "",
          "nuDoc": "",
      }

      if subtipo_inativo == "Civil":
        inativos_civil.append(reg)
        continue

      # Inativos Militares
      dt_apos_raw = (
          str(row[col_dtapos]).strip() if col_dtapos and row[col_dtapos] else ""
      )
      secretaria = (
          str(row[col_sec]).strip().upper() if col_sec and row[col_sec] else ""
      )

      dt_apos = None
      if dt_apos_raw:
        val_str = dt_apos_raw.split(" ")[0]
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
          try:
            dt_apos = datetime.strptime(val_str, fmt)
            break
          except ValueError:
            continue

      if dt_apos and dt_apos < corte_data:
        inativos_militar_rp.append(reg)
      else:
        if "SEPM" in secretaria:
          inativos_militar_sepm.append(reg)
        if "SEDEC" in secretaria:
          inativos_militar_sedec.append(reg)

  segmentos = [
      ("Inativos Civis", inativos_civil, "sirc_obitos_inativos_civil"),
      (
          "Inativos Militares RP",
          inativos_militar_rp,
          "sirc_obitos_inativos_militar_rp",
      ),
      (
          "Inativos Militares SEPM",
          inativos_militar_sepm,
          "sirc_obitos_inativos_militar_sepm",
      ),
      (
          "Inativos Militares SEDEC",
          inativos_militar_sedec,
          "sirc_obitos_inativos_militar_sedec",
      ),
  ]

  arquivos = []
  resumo = []
  for nome_base, brutos, prefixo in segmentos:
    gerados, info = registrar_resultado_base_sirc(
        nome_base, brutos, pasta_sirc, prefixo
    )
    arquivos.extend(gerados)
    if info["quantidade"] > 0:
      resumo.append(info)
  return arquivos, resumo


def processar_pensionistas_sirc(uploaded_file, pasta_sirc, subtipo_pensionista):
  separador_padrao = "|" if subtipo_pensionista == "Pensão Especial" else ";"
  sep = detectar_separador_sirc(uploaded_file, padrao=separador_padrao)
  chunks = ler_chunks_csv_sirc(uploaded_file, separador=sep)

  pensionistas_geral = []
  pensao_especial_sepm = []
  pensao_especial_sedec = []

  for chunk in chunks:
    chunk.columns = [str(c).strip().upper() for c in chunk.columns]
    cols = chunk.columns

    col_nome = _encontrar_coluna(
        cols, ["NOME.SERVIDOR", "NOME_SERVIDOR", "NOME", "NM_BENEFICIARIO"]
    )
    col_dtnasc = _encontrar_coluna(
        cols, ["DT.NASC", "DT_NASC", "DATA.NASCIMENTO", "DT_NASCIMENTO"]
    )
    col_cpf = _encontrar_coluna(cols, ["CPF", "NU_CPF"])
    col_mae = _encontrar_coluna(
        cols, ["NOME.DA.MAE", "NOME_DA_MAE", "NM_MAE", "MAE"]
    )
    col_pai = _encontrar_coluna(
        cols, ["NOME.DO.PAI", "NOME_DO_PAI", "NM_PAI", "PAI"]
    )
    col_sec = _encontrar_coluna(
        cols,
        [
            "DS_SECRETARIA_INSTITUIDOR",
            "NOME.SECRETARIA",
            "NOME_SECRETARIA",
            "SECRETARIA",
        ],
    )
    col_emp = _encontrar_coluna(
        cols, ["DS_EMPRESA_INSTITUIDOR", "EMPRESA", "ORGAO"]
    )

    dict_records = chunk.to_dict("records")

    for row in dict_records:
      nome_raw = str(row[col_nome]).strip() if col_nome and row[col_nome] else ""
      cpf_raw = str(row[col_cpf]).strip() if col_cpf and row[col_cpf] else ""

      cpf = limpar_cpf_sirc(cpf_raw)
      nome = nome_raw[:100] if nome_raw and nome_raw.lower() != "nan" else ""

      if not (nome or cpf):
        continue

      dt_nasc = (
          formatar_data_sirc(row[col_dtnasc])
          if col_dtnasc and row[col_dtnasc]
          else ""
      )
      nm_fil1_raw = str(row[col_mae]).strip() if col_mae and row[col_mae] else ""
      nm_fil2_raw = str(row[col_pai]).strip() if col_pai and row[col_pai] else ""

      reg = {
          "nome": nome,
          "dtNasc": dt_nasc,
          "cpf": cpf,
          "codIbgeMuniNasc": "",
          "nmFil1": (
              nm_fil1_raw[:100]
              if nm_fil1_raw and nm_fil1_raw.lower() != "nan"
              else ""
          ),
          "nmFil2": (
              nm_fil2_raw[:100]
              if nm_fil2_raw and nm_fil2_raw.lower() != "nan"
              else ""
          ),
          "tipoDoc": "",
          "nuDoc": "",
      }

      if subtipo_pensionista == "Pensão Especial":
        secretaria = (
            str(row[col_sec]).strip() if col_sec and row[col_sec] else ""
        )
        empresa = str(row[col_emp]).strip() if col_emp and row[col_emp] else ""
        orgao_ref = (secretaria if secretaria else empresa).upper()

        if "SEPM" in orgao_ref:
          pensao_especial_sepm.append(reg)
        if "SEDEC" in orgao_ref:
          pensao_especial_sedec.append(reg)
      else:
        pensionistas_geral.append(reg)

  segmentos = [
      ("Pensionistas", pensionistas_geral, "sirc_obitos_pensionistas"),
      (
          "Pensão Especial SEPM",
          pensao_especial_sepm,
          "sirc_obitos_pensao_especial_sepm",
      ),
      (
          "Pensão Especial SEDEC",
          pensao_especial_sedec,
          "sirc_obitos_pensao_especial_sedec",
      ),
  ]

  arquivos = []
  resumo = []
  for nome_base, brutos, prefixo in segmentos:
    gerados, info = registrar_resultado_base_sirc(
        nome_base, brutos, pasta_sirc, prefixo
    )
    arquivos.extend(gerados)
    if info["quantidade"] > 0:
      resumo.append(info)
  return arquivos, resumo