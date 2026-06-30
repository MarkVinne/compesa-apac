"""
Tratamento dos dados de pluviômetros da APAC.

Transforma a planilha original (1 linha = 1 pluviômetro em 1 mês, com
colunas 01 a 31 representando os dias) em 2 tabelas:

  1) Cadastro dos pluviômetros (1 linha por pluviômetro)
  2) Medições diárias (1 linha por medição, formato "long")
"""

import pandas as pd

# ------------------------------------------------------------------
# 1. Leitura dos arquivos
# ------------------------------------------------------------------

arquivos = [
    "dados/historico-2009-2011.xlsx",
    "dados/historico-2012-2014.xlsx",
    "dados/historico-2015-2017.xlsx",
    "dados/historico-2018-2020.xlsx",
    "dados/historico-2021-2023.xlsx",
    "dados/historico-2024-2025.xlsx",
]

df = pd.concat([pd.read_excel(arq) for arq in arquivos], ignore_index=True)

colunas_cadastro = [
    "Código GMMC", "Identificador", "Município", "Estação",
    "Latitude", "Longitude", "Microrregião", "Mesorregião", "Bacia",
]
colunas_dia = [f"{i:02d}" for i in range(1, 10)] + list(range(10, 32))


# ------------------------------------------------------------------
# 2. Tabela de cadastro dos pluviômetros
# ------------------------------------------------------------------

cadastro = df[colunas_cadastro].drop_duplicates(subset="Código GMMC").copy()

# As coordenadas vêm como texto entre aspas simples, ex: "'-7.92810000'"
cadastro["Latitude"] = cadastro["Latitude"].astype(str).str.replace("'", "").astype(float)
cadastro["Longitude"] = cadastro["Longitude"].astype(str).str.replace("'", "").astype(float)


# ------------------------------------------------------------------
# 3. Tabela de medições diárias (wide -> long)
# ------------------------------------------------------------------

medicoes = df.melt(
    id_vars=["Código GMMC", "Ano/Mês"],
    value_vars=colunas_dia,
    var_name="Dia",
    value_name="Medicao",
)

# Os números vêm no formato brasileiro (vírgula decimal) e dias sem
# medição (ex: dia 30 em fevereiro) vêm marcados com "-"
medicoes["Medicao"] = (
    medicoes["Medicao"].astype(str).str.replace(",", ".").replace("-", None)
)
medicoes["Medicao"] = pd.to_numeric(medicoes["Medicao"], errors="coerce")

# Monta a data juntando Ano/Mês + Dia. Datas que não existem no calendário
# (30 de fevereiro, 31 de abril, etc.) ficam como NaT (nulo) automaticamente.
medicoes["Data"] = pd.to_datetime(
    medicoes["Ano/Mês"] + "/" + medicoes["Dia"].astype(str),
    format="%Y/%m/%d",
    errors="coerce",
)

# Remove essas datas que não existem
medicoes = medicoes.dropna(subset=["Data"])

medicoes = medicoes[["Código GMMC", "Ano/Mês", "Data", "Medicao"]].rename(
    columns={"Código GMMC": "Identificador_Pluviometro", "Medicao": "Medicao_mm"}
)
medicoes = medicoes.sort_values(["Identificador_Pluviometro", "Data"])


# ------------------------------------------------------------------
# 4. Exportação
# ------------------------------------------------------------------

medicoes = medicoes.drop(columns="Ano/Mês")
cadastro.to_excel("saida/cadastro_pluviometros.xlsx", index=False)

# A tabela de medições pode passar do limite de 1 milhão de linhas do Excel
# conforme mais anos forem somados, então exportamos em blocos de 5 em 5 anos.
medicoes["Ano"] = medicoes["Data"].dt.year
for ano_inicio in range(medicoes["Ano"].min(), medicoes["Ano"].max() + 1, 5):
    ano_fim = min(ano_inicio + 4, medicoes["Ano"].max())
    bloco = medicoes[medicoes["Ano"].between(ano_inicio, ano_fim)].drop(columns="Ano")
    nome_arquivo = f"saida/medicoes_pluviometricas_{ano_inicio}_{ano_fim}.xlsx"
    bloco.to_excel(nome_arquivo, index=False)
    print(f"{nome_arquivo}: {len(bloco)} linhas")

print(f"Pluviômetros cadastrados: {len(cadastro)}")
print(f"Medições diárias geradas: {len(medicoes)}")