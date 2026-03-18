import pandas as pd

input_file = "data/raw/bceao_raw.csv"
output_file = "data/processed/bceao_clean.csv"

df = pd.read_csv(input_file, low_memory=False)

# garder Sénégal
df = df[df["Etats"].astype(str).str.contains("Sénégal", na=False)]

# garder seulement colonnes utiles
df_clean = df[["ANNEE","Etats"]].dropna()

df_clean.to_csv(output_file, index=False)

print("Dataset BCEAO nettoyé")
print(df_clean.head())
print("Nombre de lignes :", len(df_clean))