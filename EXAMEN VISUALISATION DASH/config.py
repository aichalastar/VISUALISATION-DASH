import pandas as pd
df = pd.read_csv("data/processed/dataset_dashboard.csv")
print(df[["ANNEE","BILAN","RESSOURCES","EMPLOI"]].head())