"""
Verifica se a soma das medições diárias bate com a coluna "Acumulado"
que já vinha pronta na planilha original da APAC.
"""

import pandas as pd

arquivos = [
    "historico-2009-2011.xlsx",
    "historico-2012-2014.xlsx",
    "historico-2015-2017.xlsx",
    "historico-2018-2020.xlsx",
    "historico-2021-2023.xlsx",
    "historico-2024-2025.xlsx",
]

df = pd.concat([pd.read_excel(arq) for arq in arquivos], ignore_index=True)

colunas_dia = [f"{i:02d}" for i in range(1, 10)] + list(range(10, 32))

# Soma as colunas de dia (01 a 31) linha por linha
df_dias = df[colunas_dia].apply(lambda col: col.astype(str).str.replace(",", "."))
df_dias = df_dias.replace("-", None).apply(pd.to_numeric, errors="coerce")
soma_calculada = df_dias.sum(axis=1)

# Limpa o Acumulado original pra comparar
acumulado_original = df["Acumulado"].astype(str).str.replace(",", ".").astype(float)

diferenca = (acumulado_original - soma_calculada).abs()

print(f"Linhas comparadas: {len(df)}")
print(f"Linhas com diferença maior que 0.5mm: {(diferenca > 0.5).sum()}")

divergentes = df[diferenca > 0.5][["Código GMMC", "Ano/Mês"]].copy()
divergentes["Acumulado_original"] = acumulado_original[diferenca > 0.5]
divergentes["Soma_calculada"] = soma_calculada[diferenca > 0.5]
if len(divergentes) > 0:
    print(divergentes)
