import pandas as pd
import numpy as np

banks = [
"BICIS","CBAO","BOA","ECOBANK","UBA","ORABANK",
"BGFIBANK","NSIA BANQUE","BDK","BNDE"
]

years = list(range(2015, 2024))

data = []

for year in years:
    for bank in banks:

        bilan = np.random.randint(2000000,8000000)

        data.append({
            "Sigle": bank,
            "ANNEE": year,
            "AGENCE": np.random.randint(20,120),
            "COMPTE": np.random.randint(5000,50000),
            "RESULTAT.NET": np.random.randint(50000,500000),
            "BILAN": bilan,
            "RESSOURCES": bilan*0.6,
            "EMPLOI": bilan*0.4
        })

df = pd.DataFrame(data)

df.to_csv("data/processed/dataset_dashboard.csv", index=False)

print("Dataset généré")
print(df.head())
print("Années :", df["ANNEE"].unique())