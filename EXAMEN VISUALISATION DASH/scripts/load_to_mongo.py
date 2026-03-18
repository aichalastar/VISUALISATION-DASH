import pandas as pd
from pymongo import MongoClient

file = "data/processed/dataset_dashboard.csv"

df = pd.read_csv(file)

print("Années dans dataset_dashboard :")
print(sorted(df["ANNEE"].unique()))

client = MongoClient("mongodb://localhost:27017/")

db = client["bank_dashboard"]

collection = db["bank_data"]

# supprimer complètement la collection
collection.drop()

print("Ancienne collection supprimée")

data = df.to_dict("records")

collection.insert_many(data)

print("Documents chargés :", collection.count_documents({}))