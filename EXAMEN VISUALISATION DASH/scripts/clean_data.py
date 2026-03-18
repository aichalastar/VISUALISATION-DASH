import pandas as pd

df = pd.read_csv("data/raw/bceao_tables.csv")

df.fillna(0, inplace=True)

df.drop_duplicates(inplace=True)

df["ANNEE"] = df["ANNEE"].astype(int)

df.to_csv("data/processed/bceao_clean.csv", index=False)

print("Nettoyage terminé")