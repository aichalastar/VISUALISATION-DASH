import pdfplumber
import pandas as pd
import os

pdf_folder = "data/pdf"
output_file = "data/raw/bceao_raw.csv"

tables = []

for file in os.listdir(pdf_folder):

    if file.endswith(".pdf"):

        year = int(file.split("_")[-1].replace(".pdf",""))

        pdf_path = os.path.join(pdf_folder, file)

        print("Extraction :", file)

        with pdfplumber.open(pdf_path) as pdf:

            for page in pdf.pages:

                table = page.extract_table()

                if table:

                    try:

                        df = pd.DataFrame(table[1:], columns=table[0])

                        # nettoyer colonnes
                        df.columns = [str(c).strip() for c in df.columns]

                        # supprimer colonnes dupliquées
                        df = df.loc[:,~df.columns.duplicated()]

                        df["ANNEE"] = year

                        tables.append(df)

                    except:
                        pass

# concat sécurisé
final_df = pd.concat(tables, ignore_index=True, sort=False)

final_df.to_csv(output_file, index=False)

print("Extraction terminée")
print("Lignes :", len(final_df))
print("Colonnes :", len(final_df.columns))