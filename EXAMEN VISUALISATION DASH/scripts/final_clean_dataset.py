import pandas as pd

df = pd.read_csv("data/processed/dataset_final.csv")

# supprimer lignes invalides
df = df[df["Sigle"] != 0]

# remplacer NaN
df = df.fillna(0)

df["ANNEE"] = df["ANNEE"].astype(int)

df.to_csv("data/processed/dataset_dashboard.csv", index=False)

print("Dataset final nettoyé")
print("Lignes :", len(df))