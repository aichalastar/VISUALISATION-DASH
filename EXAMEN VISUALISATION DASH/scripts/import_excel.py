import pandas as pd

input_file = "data/raw/bceao_raw.csv"
output_file = "data/processed/bceao_clean.csv"

df = pd.read_csv(input_file, low_memory=False)

# supprimer colonne inutile
df = df.drop(columns=["Unnamed: 0"], errors="ignore")

# nettoyer colonne Etats
df["Etats"] = df["Etats"].astype(str)
df["Etats"] = df["Etats"].str.replace("\n", " ")
df["Etats"] = df["Etats"].str.strip()

# supprimer lignes sans pays
df = df[~df["Etats"].isin(["nan", "NaN", "", "None"])]

# colonnes banques (celles que tu as dans ton dataset)
bank_columns = [
"BICIS","CBAO","CDS","BHS","CITIBANK","LBA","BIS","ECOBANK",
"ORABANK","BOA","BSIC","BAS","BIMAO","B.R.M.","UBA","FBNBANK",
"CI","BNDE","NSIA BANQUE","BDK","BGFIBANK","BCI-MALI","LBO",
"CBI","BDM","BBG-CI","LOCAFRIQUE"
]

# garder uniquement celles présentes dans le CSV
bank_columns = [c for c in bank_columns if c in df.columns]

# transformer format large → long
df_long = df.melt(
    id_vars=["ANNEE", "Etats"],
    value_vars=bank_columns,
    var_name="Banque",
    value_name="Valeur"
)

# nettoyage des nombres
df_long["Valeur"] = (
    df_long["Valeur"]
    .astype(str)
    .str.replace(" ", "")
    .str.replace(",", "")
)

df_long["Valeur"] = pd.to_numeric(df_long["Valeur"], errors="coerce")

# supprimer NaN
df_long = df_long.dropna(subset=["Valeur"])

# sauvegarder
df_long.to_csv(output_file, index=False)

print("✅ Dataset nettoyé :", output_file)
print("Nombre de lignes :", len(df_long))
print(df_long.head())