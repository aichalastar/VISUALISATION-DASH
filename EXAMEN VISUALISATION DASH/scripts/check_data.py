import pandas as pd

print("Chargement du fichier...")

# lire le fichier
df = pd.read_csv("data/cleaned/banks_kpi.csv")

print("\nDimensions du dataset :")
print(df.shape)

print("\nColonnes du dataset :")
print(list(df.columns))

print("\nPremières lignes :")
print(df.head())