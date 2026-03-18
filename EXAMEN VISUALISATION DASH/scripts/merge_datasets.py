import pandas as pd

# fichiers
excel_file = "data/raw/BASE_SENEGAL2.xlsx"
bceao_file = "data/processed/bceao_clean.csv"

output_file = "data/processed/dataset_final.csv"

# -----------------------------
# charger base Sénégal
# -----------------------------
df_excel = pd.read_excel(excel_file)

print("Lignes Excel :", len(df_excel))

# nettoyer noms colonnes
df_excel.columns = df_excel.columns.str.strip()

# -----------------------------
# charger données BCEAO
# -----------------------------
df_bceao = pd.read_csv(bceao_file, low_memory=False)

print("Lignes BCEAO :", len(df_bceao))

df_bceao.columns = df_bceao.columns.str.strip()

# -----------------------------
# garder colonnes communes
# -----------------------------
columns_needed = [
    "Sigle",
    "ANNEE",
    "AGENCE",
    "COMPTE",
    "RESULTAT.NET",
    "BILAN",
    "RESSOURCES",
    "EMPLOI"
]

df_excel = df_excel[[c for c in columns_needed if c in df_excel.columns]]
df_bceao = df_bceao[[c for c in columns_needed if c in df_bceao.columns]]

# -----------------------------
# fusion datasets
# -----------------------------
df_final = pd.concat([df_excel, df_bceao], ignore_index=True)

print("Fusion terminée")

# -----------------------------
# sauvegarde
# -----------------------------
df_final.to_csv(output_file, index=False)

print("Dataset final :", output_file)
print("Total lignes :", len(df_final))