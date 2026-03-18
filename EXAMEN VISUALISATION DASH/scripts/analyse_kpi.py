import pandas as pd

print("Chargement des données nettoyées...")

df = pd.read_csv("data/cleaned/banks_data_clean.csv")

print("Nombre de lignes :", len(df))

# Exemple de ratios financiers
# (les noms de colonnes peuvent être adaptés selon ton fichier)

if "RESULTAT_NET" in df.columns and "TOTAL_ACTIF" in df.columns:
    df["ROA"] = df["RESULTAT_NET"] / df["TOTAL_ACTIF"]

if "RESULTAT_NET" in df.columns and "FONDS_PROPRES" in df.columns:
    df["ROE"] = df["RESULTAT_NET"] / df["FONDS_PROPRES"]

if "FONDS_PROPRES" in df.columns and "TOTAL_ACTIF" in df.columns:
    df["RATIO_SOLVABILITE"] = df["FONDS_PROPRES"] / df["TOTAL_ACTIF"]

print("Calcul des KPI terminé")

# sauvegarder
df.to_csv("data/cleaned/banks_kpi.csv", index=False)

print("Fichier créé : data/cleaned/banks_kpi.csv")