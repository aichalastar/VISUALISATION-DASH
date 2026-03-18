import pandas as pd

df = pd.read_csv("data/processed/dataset_dashboard.csv")

print("Colonnes :")
print(df.columns)

print("\nAnnées présentes :")
print(df["ANNEE"].unique())

print("\nDonnées 2021 :")
print(df[df["ANNEE"] == 2021].head())

print("\nDonnées 2022 :")
print(df[df["ANNEE"] == 2022].head())

print("\nDonnées 2023 :")
print(df[df["ANNEE"] == 2023].head())