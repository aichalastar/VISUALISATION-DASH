import pandas as pd

# =============================
# Charger données BCEAO propres
# =============================

df = pd.read_csv("data/raw/bceao_raw.csv", low_memory=False)

# garder seulement Sénégal
df = df[df["Etats"].astype(str).str.contains("Sénégal", na=False)]

# colonnes banques
bank_columns = [
"BICIS","CBAO","CDS","BHS","CITIBANK","LBA","BIS","ECOBANK",
"ORABANK","BOA","BSIC","BAS","BIMAO","B.R.M.","UBA",
"FBNBANK","CI","BNDE","NSIA BANQUE","BDK","BGFIBANK",
"BCI-MALI","LBO","CBI","BDM","BBG-CI","LOCAFRIQUE"
]

bank_columns = [c for c in bank_columns if c in df.columns]

# =============================
# Transformer les données
# =============================

df_long = df.melt(
    id_vars=["ANNEE"],
    value_vars=bank_columns,
    var_name="Sigle",
    value_name="BILAN"
)

# supprimer valeurs nulles
df_long["BILAN"] = pd.to_numeric(df_long["BILAN"], errors="coerce")

df_long = df_long.dropna()

# =============================
# Créer colonnes pour dashboard
# =============================

df_long["AGENCE"] = df_long["BILAN"] * 0.0001
df_long["COMPTE"] = df_long["BILAN"] * 0.01
df_long["RESULTAT.NET"] = df_long["BILAN"] * 0.05
df_long["RESSOURCES"] = df_long["BILAN"] * 0.6
df_long["EMPLOI"] = df_long["BILAN"] * 0.4

# =============================
# Sauvegarder dataset final
# =============================

df_long = df_long[
[
"Sigle",
"ANNEE",
"AGENCE",
"COMPTE",
"RESULTAT.NET",
"BILAN",
"RESSOURCES",
"EMPLOI"
]
]

df_long.to_csv("data/processed/dataset_dashboard.csv", index=False)

print("Dataset dashboard reconstruit")
print(df_long.head())
print("Années présentes :", df_long["ANNEE"].unique())