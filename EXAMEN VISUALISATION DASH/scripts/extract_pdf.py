import pdfplumber
import pandas as pd
import os

pdf_path = "data/pdf/bceao_2023.pdf"

if not os.path.exists(pdf_path):
    print("❌ PDF non trouvé :", pdf_path)
    exit()

tables = []

with pdfplumber.open(pdf_path) as pdf:

    print("Nombre de pages :", len(pdf.pages))

    for i, page in enumerate(pdf.pages):

        try:
            table = page.extract_table()

            if table and len(table) > 1:

                # transformer en dataframe
                df = pd.DataFrame(table)

                # ajouter numéro de page
                df["page"] = i + 1

                tables.append(df)

        except Exception as e:
            print(f"⚠️ erreur page {i+1} :", e)

if len(tables) == 0:
    print("❌ aucune table trouvée")
    exit()

# concat robuste
final_df = pd.concat(tables, ignore_index=True)

# créer dossier si nécessaire
os.makedirs("data/raw", exist_ok=True)

output_file = "data/raw/bceao_extraction_raw.csv"

final_df.to_csv(output_file, index=False)

print("✅ Extraction terminée")
print("📄 fichier créé :", output_file)
print("📊 lignes extraites :", len(final_df))