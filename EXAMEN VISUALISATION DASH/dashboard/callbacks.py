import pandas as pd
import plotly.express as px
from dash.dependencies import Input, Output

from server import app
from database.mongo_connection import load_data

# Charger les données depuis MongoDB
df = load_data()

# Nettoyage des données
df["ANNEE"] = pd.to_numeric(df["ANNEE"], errors="coerce")
df = df.dropna(subset=["ANNEE"])
df["ANNEE"] = df["ANNEE"].astype(int)

# Coordonnées (Dakar pour l’exemple)
df["lat"] = 14.7167
df["lon"] = -17.4677


@app.callback(
    [
        Output("kpi-banques", "children"),
        Output("kpi-agences", "children"),
        Output("kpi-comptes", "children"),
        Output("kpi-resultat", "children"),
        Output("resultat-bank-chart", "figure"),
        Output("resultat-annee-chart", "figure"),
        Output("ranking-chart", "figure"),
        Output("map-chart", "figure"),
        Output("radar-chart", "figure"),
    ],
    [
        Input("bank_filter", "value"),
        Input("year_filter", "value"),
    ]
)
def update_dashboard(bank, year):

    dff = df.copy()

    # Filtre banque
    if bank:
        dff = dff[dff["Sigle"].isin(bank)]

    # Filtre année
    if year:
        dff = dff[dff["ANNEE"].isin(year)]

    # KPI
    banques = dff["Sigle"].nunique()
    agences = dff["AGENCE"].sum()
    comptes = dff["COMPTE"].sum()
    resultat = dff["RESULTAT.NET"].sum()

    # Graphique 1 : Résultat net par banque
    fig1 = px.bar(
        dff,
        x="Sigle",
        y="RESULTAT.NET",
        title="Net Profit by Bank"
    )

    # Graphique 2 : évolution résultat net
    fig2 = px.line(
        dff,
        x="ANNEE",
        y="RESULTAT.NET",
        color="Sigle",
        markers=True,
        title="Net Profit Evolution"
    )

    # Graphique 3 : classement bilan
    fig3 = px.bar(
        dff,
        x="Sigle",
        y="BILAN",
        title="Bank Ranking by Assets"
    )

    # Carte des banques
    fig4 = px.scatter_mapbox(
        dff,
        lat="lat",
        lon="lon",
        hover_name="Sigle",
        size=dff["RESULTAT.NET"].abs(),
        zoom=6,
        mapbox_style="open-street-map",
        title="Bank Locations"
    )

    # Radar chart corrigé
    fig5 = px.bar_polar(
        dff,
        r="RESULTAT.NET",
        theta="Sigle",
        title="Bank Comparison"
    )

    return (
        banques,
        agences,
        comptes,
        f"{resultat:,.0f}",
        fig1,
        fig2,
        fig3,
        fig4,
        fig5
    )