import pandas as pd
from pymongo import MongoClient


def load_data():

    client = MongoClient("mongodb://localhost:27017/")

    db = client["bank_dashboard"]

    collection = db["bank_data"]

    data = list(collection.find({}, {"_id": 0}))

    # vérifier si la base est vide
    if len(data) == 0:
        print("⚠️ MongoDB vide")
        return pd.DataFrame()

    df = pd.DataFrame(data)

    # nettoyage types
    if "ANNEE" in df.columns:
        df["ANNEE"] = pd.to_numeric(df["ANNEE"], errors="coerce")

    if "AGENCE" in df.columns:
        df["AGENCE"] = pd.to_numeric(df["AGENCE"], errors="coerce")

    if "COMPTE" in df.columns:
        df["COMPTE"] = pd.to_numeric(df["COMPTE"], errors="coerce")

    if "RESULTAT.NET" in df.columns:
        df["RESULTAT.NET"] = pd.to_numeric(df["RESULTAT.NET"], errors="coerce")

    if "BILAN" in df.columns:
        df["BILAN"] = pd.to_numeric(df["BILAN"], errors="coerce")

    if "RESSOURCES" in df.columns:
        df["RESSOURCES"] = pd.to_numeric(df["RESSOURCES"], errors="coerce")

    if "EMPLOI" in df.columns:
        df["EMPLOI"] = pd.to_numeric(df["EMPLOI"], errors="coerce")

    print("✅ Données MongoDB chargées")
    print("Lignes :", len(df))
    print("Colonnes :", df.columns.tolist())

    return df