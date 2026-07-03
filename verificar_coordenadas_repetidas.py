import pandas as pd

# Os 4 arquivos de medições não têm Latitude/Longitude, só o cadastro tem.
medicoes = [
    'saida/medicoes_pluviometricas_2009_2013.xlsx',
    'saida/medicoes_pluviometricas_2014_2018.xlsx',
    'saida/medicoes_pluviometricas_2019_2023.xlsx',
    'saida/medicoes_pluviometricas_2024_2025.xlsx',
]
for arquivo in medicoes:
    pd.read_excel(arquivo)

cadastro = pd.read_excel('saida/cadastro_pluviometros.xlsx')

# Mantém só as linhas cuja Latitude+Longitude é EXATAMENTE igual à de outra linha
repetidos = cadastro[cadastro.duplicated(subset=['Latitude', 'Longitude'], keep=False)]
repetidos = repetidos.sort_values(['Latitude', 'Longitude'])

print(repetidos[['Código GMMC', 'Estação', 'Latitude', 'Longitude']].to_string(index=False))
print(f"\nTotal de estações com coordenada repetida: {len(repetidos)}")
