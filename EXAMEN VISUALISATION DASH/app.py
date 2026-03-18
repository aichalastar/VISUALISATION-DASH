import dash
from dash import dcc, html
from dash.dependencies import Input, Output, State
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import dash_bootstrap_components as dbc
import energy_dashboard
import insurance_dashboard

# PDF generation
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io
import base64

from server import server

# ==============================
# DATA
# ==============================

df = pd.read_csv("data/processed/dataset_dashboard.csv")
df["ANNEE"] = df["ANNEE"].astype(int)

# --- Forcer le type numérique sur toutes les colonnes financières ---
# Evite que certains navigateurs interprètent les valeurs comme des dates
NUMERIC_COLS = ["BILAN", "EMPLOI", "RESSOURCES", "RESULTAT.NET", "AGENCE", "COMPTE"]
for col in NUMERIC_COLS:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(float)

# --- Ratios calculés ---
df["ROA"] = df["RESULTAT.NET"] / df["BILAN"].replace(0, 1)
df["LDR"] = df["EMPLOI"] / df["RESSOURCES"].replace(0, 1)

# ROE : Résultat Net / Fonds Propres
if "FONDS_PROPRES" in df.columns:
    df["ROE"] = df["RESULTAT.NET"] / df["FONDS_PROPRES"].replace(0, 1)
else:
    # Estimation prudentielle : 8% du bilan (norme UEMOA / Bâle)
    df["FONDS_PROPRES"] = df["BILAN"] * 0.08
    df["ROE"] = df["RESULTAT.NET"] / df["FONDS_PROPRES"].replace(0, 1)

# Ratio de solvabilité : Fonds Propres / Total Actifs
df["SOLVABILITE"] = df["FONDS_PROPRES"] / df["BILAN"].replace(0, 1)

# NIM — Marge nette d'intérêt
if "PRODUIT_NET_BANCAIRE" in df.columns:
    df["NIM"] = df["PRODUIT_NET_BANCAIRE"] / df["EMPLOI"].replace(0, 1)
else:
    df["NIM"] = df["RESULTAT.NET"] / df["EMPLOI"].replace(0, 1)

years = sorted(df["ANNEE"].unique())

coords = {
    "BICIS":   (14.7167, -17.4677),
    "CBAO":    (14.6928, -17.4467),
    "BOA":     (14.6937, -17.4441),
    "ECOBANK": (14.6952, -17.4510),
    "UBA":     (14.7021, -17.4563),
}
df["lat"] = df["Sigle"].map(lambda x: coords.get(x, (14.7, -17.45))[0])
df["lon"] = df["Sigle"].map(lambda x: coords.get(x, (14.7, -17.45))[1])

# Types d'indicateurs pour le filtre
INDICATOR_TYPES = {
    "Bilan":             ["BILAN"],
    "Emplois":           ["EMPLOI"],
    "Ressources":        ["RESSOURCES"],
    "Fonds Propres":     ["FONDS_PROPRES"],
    "Résultat Net":      ["RESULTAT.NET"],
    "Ratios Financiers": ["ROA", "ROE", "LDR", "SOLVABILITE", "NIM"],
}

# ==============================
# PLOTLY THEME
# ==============================

ACCENT_COLORS = ["#f5a623", "#e8704a", "#4ac8e8", "#7ed48a", "#c97ef7", "#f76fa3"]

def apply_theme(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="'Cormorant Garamond', serif", color="#e2d9c5", size=13),
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(bgcolor="rgba(20,16,10,0.6)", bordercolor="rgba(245,166,35,0.3)", borderwidth=1),
        xaxis=dict(gridcolor="rgba(255,200,100,0.08)", zerolinecolor="rgba(255,200,100,0.08)", tickfont=dict(size=11), type="-"),
        yaxis=dict(gridcolor="rgba(255,200,100,0.08)", zerolinecolor="rgba(255,200,100,0.08)", tickfont=dict(size=11), type="-"),
        colorway=ACCENT_COLORS,
        hoverlabel=dict(bgcolor="rgba(20,16,10,0.95)", bordercolor="#f5a623", font_size=12, font_family="'Cormorant Garamond', serif"),
    )
    return fig

# ==============================
# PDF GENERATOR
# ==============================

def generate_pdf_report(year, bank=None):
    buffer = io.BytesIO()

    if bank:
        d = df[(df["ANNEE"] == year) & (df["Sigle"] == bank)]
        title_bank = bank
    else:
        d = df[df["ANNEE"] == year]
        title_bank = "Secteur Bancaire"

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm,   bottomMargin=2*cm,
    )

    style_title    = ParagraphStyle("title",    fontSize=22, textColor=colors.HexColor("#f5a623"),
                                    alignment=TA_CENTER, spaceAfter=6, fontName="Helvetica-Bold")
    style_subtitle = ParagraphStyle("subtitle", fontSize=12, textColor=colors.HexColor("#888888"),
                                    alignment=TA_CENTER, spaceAfter=20)
    style_section  = ParagraphStyle("section",  fontSize=14, textColor=colors.HexColor("#f5a623"),
                                    spaceBefore=16, spaceAfter=6, fontName="Helvetica-Bold")
    style_footer   = ParagraphStyle("footer",   fontSize=8,  textColor=colors.HexColor("#aaaaaa"),
                                    alignment=TA_CENTER, spaceBefore=20)

    TABLE_STYLE = TableStyle([
        ("BACKGROUND",     (0, 0), (-1, 0), colors.HexColor("#f5a623")),
        ("TEXTCOLOR",      (0, 0), (-1, 0), colors.white),
        ("FONTNAME",       (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#fafafa"), colors.HexColor("#f0f0f0")]),
        ("GRID",           (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
        ("PADDING",        (0, 0), (-1, -1), 6),
    ])

    def fmt(n):
        try:
            n = float(n)
            if abs(n) >= 1_000_000_000: return f"{n/1_000_000_000:.2f} B FCFA"
            if abs(n) >= 1_000_000:     return f"{n/1_000_000:.1f} M FCFA"
            if abs(n) >= 1_000:         return f"{n/1_000:.1f} K FCFA"
            return f"{n:.2f}"
        except: return str(n)

    def pct(n):
        try: return f"{float(n)*100:.2f} %"
        except: return str(n)

    elements = []

    # En-tête
    elements.append(Spacer(1, 0.5*cm))
    elements.append(Paragraph("BANKING SÉNÉGAL", style_title))
    elements.append(Paragraph(f"Rapport de Positionnement — {title_bank} — Exercice {year}", style_subtitle))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#f5a623")))
    elements.append(Spacer(1, 0.5*cm))

    # 1. Bilan
    elements.append(Paragraph("1. Bilan (Actif / Passif / Capital)", style_section))
    bilan_rows = [
        ["Indicateur", "Valeur"],
        ["Total Actif (Bilan)", fmt(d["BILAN"].sum())],
        ["Emplois (Crédits & Placements)", fmt(d["EMPLOI"].sum())],
        ["Ressources (Dépôts & Emprunts)", fmt(d["RESSOURCES"].sum())],
    ]
    if "ACTIF" in d.columns:
        bilan_rows.insert(2, ["Actif", fmt(d["ACTIF"].sum())])
    if "PASSIF" in d.columns:
        bilan_rows.insert(3, ["Passif", fmt(d["PASSIF"].sum())])
    t = Table(bilan_rows, colWidths=[10*cm, 7*cm])
    t.setStyle(TABLE_STYLE)
    elements.append(t)

    # 2. Fonds Propres
    elements.append(Paragraph("2. Fonds Propres", style_section))
    fp_rows = [
        ["Indicateur", "Valeur"],
        ["Fonds Propres", fmt(d["FONDS_PROPRES"].sum())],
        ["Ratio de Solvabilité (FP / Actifs)", pct(d["SOLVABILITE"].mean())],
    ]
    t2 = Table(fp_rows, colWidths=[10*cm, 7*cm])
    t2.setStyle(TABLE_STYLE)
    elements.append(t2)

    # 3. Ratios Financiers
    elements.append(Paragraph("3. Analyse Financière — Ratios Clés", style_section))
    ratio_rows = [
        ["Ratio", "Valeur", "Description"],
        ["ROA — Rendement des Actifs",       pct(d["ROA"].mean()),         "Résultat Net / Total Actifs"],
        ["ROE — Rentabilité Fonds Propres",  pct(d["ROE"].mean()),         "Résultat Net / Fonds Propres"],
        ["LDR — Ratio Prêts / Dépôts",       pct(d["LDR"].mean()),         "Emplois / Ressources"],
        ["Solvabilité",                      pct(d["SOLVABILITE"].mean()), "Fonds Propres / Total Actifs"],
        ["NIM — Marge Nette d'Intérêt",      pct(d["NIM"].mean()),         "Résultat / Emplois"],
    ]
    t3 = Table(ratio_rows, colWidths=[6*cm, 4*cm, 7*cm])
    t3.setStyle(TABLE_STYLE)
    elements.append(t3)

    # 4. Performance par banque
    elements.append(Paragraph("4. Performance par Banque", style_section))
    perf_rows = [["Banque", "Bilan", "Résultat Net", "ROA", "ROE", "Solvabilité"]]
    for _, row in d.iterrows():
        perf_rows.append([
            row["Sigle"],
            fmt(row["BILAN"]),
            fmt(row["RESULTAT.NET"]),
            pct(row["ROA"]),
            pct(row["ROE"]),
            pct(row["SOLVABILITE"]),
        ])
    t4 = Table(perf_rows, colWidths=[3*cm, 4*cm, 3.5*cm, 2.5*cm, 2.5*cm, 3*cm])
    t4.setStyle(TABLE_STYLE)
    elements.append(t4)

    # Pied de page
    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc")))
    elements.append(Paragraph(
        f"Rapport généré automatiquement — Banking Sénégal Dashboard — Exercice {year} — UEMOA / BCEAO",
        style_footer
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()


# ==============================
# APP
# ==============================

app = dash.Dash(
    __name__,
    server=server,
    url_base_pathname="/banking/",
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;0,700;1,300;1,400&family=Bebas+Neue&family=Space+Mono:wght@400;700&display=swap",
    ],
)

app.title = "Secteur Bancaire Senegal"

# ==============================
# CSS
# ==============================

app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
:root {
    --gold:        #f5a623;
    --gold-light:  #ffd780;
    --gold-dim:    rgba(245,166,35,0.15);
    --deep:        #0a0704;
    --dark:        #100d08;
    --card-bg:     rgba(255,255,255,0.035);
    --card-border: rgba(245,166,35,0.18);
    --text:        #e2d9c5;
    --text-muted:  #8a7f6e;
}
* { box-sizing: border-box; }
body {
    background: var(--deep);
    background-image:
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(245,166,35,0.12) 0%, transparent 60%),
        radial-gradient(ellipse 40% 40% at 90% 80%, rgba(232,112,74,0.08) 0%, transparent 50%);
    font-family: 'Cormorant Garamond', serif;
    color: var(--text);
    min-height: 100vh;
    overflow-x: hidden;
}
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--dark); }
::-webkit-scrollbar-thumb { background: var(--gold); border-radius: 3px; }
.dashboard-header {
    position: relative; padding: 60px 0 40px;
    text-align: center; overflow: hidden;
}
.dashboard-header::before {
    content: ''; position: absolute;
    top: 0; left: 50%; transform: translateX(-50%);
    width: 600px; height: 2px;
    background: linear-gradient(90deg, transparent, var(--gold), transparent);
    animation: shimmer 3s ease-in-out infinite;
}
.dashboard-header::after {
    content: ''; position: absolute;
    bottom: 0; left: 50%; transform: translateX(-50%);
    width: 400px; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(245,166,35,0.4), transparent);
}
@keyframes shimmer {
    0%, 100% { opacity: 0.4; width: 300px; }
    50%       { opacity: 1;   width: 700px; }
}
.header-eyebrow {
    font-family: 'Space Mono', monospace; font-size: 11px;
    letter-spacing: 5px; color: var(--gold); text-transform: uppercase;
    margin-bottom: 12px; opacity: 0; animation: fadeUp 0.8s ease forwards 0.2s;
}
.header-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(42px, 6vw, 80px);
    letter-spacing: 6px; color: #fff; line-height: 1; margin: 0;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.4s;
}
.header-title span { color: var(--gold); }
.header-subtitle {
    font-size: 16px; font-style: italic; color: var(--text-muted); margin-top: 10px;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.6s;
}
.header-ornament {
    display: flex; align-items: center; justify-content: center;
    gap: 20px; margin-top: 20px;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.8s;
}
.header-ornament span { width: 60px; height: 1px; background: linear-gradient(90deg, transparent, var(--gold)); }
.header-ornament span:last-child { background: linear-gradient(90deg, var(--gold), transparent); }
.header-ornament-diamond {
    width: 8px; height: 8px; background: var(--gold);
    transform: rotate(45deg); box-shadow: 0 0 12px var(--gold);
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}
.controls-bar {
    background: rgba(255,255,255,0.025);
    border: 1px solid var(--card-border); border-radius: 4px;
    margin-bottom: 32px; backdrop-filter: blur(10px);
    opacity: 0; animation: fadeUp 0.8s ease forwards 1s;
    overflow: hidden;
}
.controls-row {
    display: flex; align-items: center;
    padding: 14px 24px; gap: 0;
}
.controls-row:first-child {
    border-bottom: 1px solid rgba(245,166,35,0.1);
}
.controls-divider {
    width: 1px; height: 32px; flex-shrink: 0;
    background: rgba(245,166,35,0.15); margin: 0 20px;
}
.controls-group {
    display: flex; align-items: center; gap: 10px; flex: 1;
}
.controls-label {
    font-family: 'Space Mono', monospace; font-size: 9px;
    letter-spacing: 3px; color: var(--text-muted);
    text-transform: uppercase; white-space: nowrap; flex-shrink: 0;
}
.Select-control { background: rgba(255,255,255,0.04) !important; border-color: rgba(245,166,35,0.3) !important; border-radius: 2px !important; }
.Select-menu-outer { background: #1a1408 !important; border-color: rgba(245,166,35,0.3) !important; }
.Select-option { color: var(--text) !important; background: transparent !important; }
.Select-option:hover { background: var(--gold-dim) !important; }
.Select-value-label { color: var(--text) !important; }
.Select--single > .Select-control .Select-value { color: var(--text) !important; }
.btn-download-custom {
    font-family: 'Space Mono', monospace; font-size: 10px;
    letter-spacing: 3px; text-transform: uppercase;
    padding: 10px 24px; background: transparent;
    border: 1px solid var(--gold); color: var(--gold);
    cursor: pointer; position: relative; overflow: hidden;
    transition: all 0.3s ease;
}
.btn-download-custom::before {
    content: ''; position: absolute;
    top: 0; left: -100%; width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(245,166,35,0.15), transparent);
    transition: left 0.4s ease;
}
.btn-download-custom:hover::before { left: 100%; }
.btn-download-custom:hover { background: var(--gold-dim); box-shadow: 0 0 20px rgba(245,166,35,0.3); color: var(--gold-light); }
.section-title { font-family: 'Bebas Neue', sans-serif; font-size: 28px; letter-spacing: 4px; color: #fff; margin-bottom: 4px; }
.section-line  { width: 40px; height: 2px; background: var(--gold); margin-bottom: 24px; }
.kpi-card {
    background: var(--card-bg); border: 1px solid var(--card-border);
    border-left: 2px solid var(--gold); padding: 12px 14px;
    position: relative; overflow: hidden;
    transition: all 0.3s cubic-bezier(0.23, 1, 0.32, 1);
    backdrop-filter: blur(10px);
    opacity: 0; animation: fadeUp 0.6s ease forwards;
    display: flex; flex-direction: column; justify-content: space-between;
    min-height: 80px;
}
.kpi-card::before {
    content: ''; position: absolute; top: 0; right: 0;
    width: 40px; height: 40px;
    background: radial-gradient(circle, var(--gold-dim), transparent);
    border-radius: 0 0 0 100%;
}
.kpi-card:hover {
    border-color: rgba(245,166,35,0.5);
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.4), 0 0 12px rgba(245,166,35,0.08);
}
.kpi-header { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.kpi-icon  { font-size: 13px; opacity: 0.75; line-height: 1; }
.kpi-label { font-family: 'Space Mono', monospace; font-size: 8px; letter-spacing: 2px; color: var(--text-muted); text-transform: uppercase; }
.kpi-value { font-family: 'Bebas Neue', sans-serif; font-size: 22px; letter-spacing: 1px; color: #fff; line-height: 1; margin-top: 2px; }
.kpi-value.accent { color: var(--gold); }
.kpi-bar {
    position: absolute; bottom: 0; left: 0; height: 1px;
    background: linear-gradient(90deg, var(--gold), transparent);
    animation: kpiBar 2s ease-in-out infinite alternate;
}
@keyframes kpiBar {
    from { width: 20%; opacity: 0.3; }
    to   { width: 70%; opacity: 0.8; }
}
.chart-card {
    background: var(--card-bg); border: 1px solid var(--card-border);
    padding: 24px; margin-bottom: 24px;
    position: relative; overflow: hidden;
    backdrop-filter: blur(8px); transition: border-color 0.3s ease;
}
.chart-card::after {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, var(--gold), transparent);
    opacity: 0; transition: opacity 0.3s ease;
}
.chart-card:hover { border-color: rgba(245,166,35,0.35); }
.chart-card:hover::after { opacity: 1; }
.chart-title    { font-family: 'Bebas Neue', sans-serif; font-size: 20px; letter-spacing: 3px; color: #fff; margin-bottom: 2px; }
.chart-subtitle { font-size: 12px; font-style: italic; color: var(--text-muted); margin-bottom: 16px; }
.ticker-bar {
    background: rgba(245,166,35,0.08);
    border-top: 1px solid rgba(245,166,35,0.2);
    border-bottom: 1px solid rgba(245,166,35,0.2);
    padding: 10px 0; overflow: hidden; margin: 32px 0;
}
.ticker-content {
    display: flex; gap: 60px;
    animation: ticker 20s linear infinite;
    white-space: nowrap; font-family: 'Space Mono', monospace;
    font-size: 11px; color: var(--gold); letter-spacing: 2px;
}
@keyframes ticker {
    from { transform: translateX(0); }
    to   { transform: translateX(-50%); }
}
.ticker-item { display: flex; align-items: center; gap: 8px; }
.ticker-dot {
    width: 5px; height: 5px; background: var(--gold); border-radius: 50%;
    animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.5; transform: scale(0.8); }
}
.senegal-flag { display: inline-flex; gap: 3px; margin-left: 12px; vertical-align: middle; }
.flag-stripe  { width: 5px; height: 18px; border-radius: 1px; }
.dashboard-footer {
    text-align: center; padding: 40px 20px;
    border-top: 1px solid var(--card-border); margin-top: 40px;
    font-family: 'Space Mono', monospace; font-size: 10px;
    letter-spacing: 2px; color: var(--text-muted);
}
.footer-diamond { color: var(--gold); margin: 0 8px; font-size: 8px; }
._dash-loading { background: rgba(10,7,4,0.8) !important; backdrop-filter: blur(10px) !important; }
@media (max-width: 768px) {
    .header-title { font-size: 36px; }
    .controls-bar { flex-direction: column; gap: 12px; }
}
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
"""

# ==============================
# HELPER COMPONENTS
# ==============================

def make_kpi_card(icon, label, card_id, delay_ms, accent=False):
    return html.Div([
        html.Div([
            html.Span(icon, className="kpi-icon"),
            html.Span(label, className="kpi-label"),
        ], className="kpi-header"),
        html.Div(id=card_id, className="kpi-value accent" if accent else "kpi-value"),
        html.Div(className="kpi-bar"),
    ], className="kpi-card", style={"animationDelay": f"{delay_ms}ms"})


def make_chart_card(title, subtitle, graph_id):
    return html.Div([
        html.Div(title, className="chart-title"),
        html.Div(subtitle, className="chart-subtitle"),
        dcc.Graph(id=graph_id, config={"displayModeBar": False}),
    ], className="chart-card")


def make_ticker():
    items = [
        "BICIS", "CBAO", "BOA", "ECOBANK", "UBA",
        "SECTEUR BANCAIRE", "DAKAR", "UEMOA", "BCEAO",
        "BICIS", "CBAO", "BOA", "ECOBANK", "UBA",
        "SECTEUR BANCAIRE", "DAKAR", "UEMOA", "BCEAO",
    ]
    return html.Div(className="ticker-bar", children=[
        html.Div(className="ticker-content", children=[
            html.Div([html.Div(className="ticker-dot"), html.Span(item)], className="ticker-item")
            for item in items
        ])
    ])

# ==============================
# LAYOUT
# ==============================

app.layout = html.Div([

    # HEADER
    html.Div(className="dashboard-header", children=[
        html.Div("Analyse du Secteur Financier", className="header-eyebrow"),
        html.H1(["BANKING ", html.Span("SENEGAL")], className="header-title"),
        html.Div([
            "Tableau de bord analytique - Performance & Indicateurs Cles",
            html.Span([
                html.Span(className="flag-stripe", style={"background": "#00853F"}),
                html.Span(className="flag-stripe", style={"background": "#FDEF42"}),
                html.Span(className="flag-stripe", style={"background": "#E31B23"}),
            ], className="senegal-flag"),
        ], className="header-subtitle"),
        html.Div([
            html.Span(),
            html.Div(className="header-ornament-diamond"),
            html.Span(),
        ], className="header-ornament"),
    ]),

    # MAIN
    html.Div(style={"maxWidth": "1400px", "margin": "0 auto", "padding": "0 24px"}, children=[

        # ── CONTROLS ──
        html.Div(className="controls-bar", children=[

            # Ligne 1 : Filtres de visualisation
            html.Div(className="controls-row", children=[
                html.Div(className="controls-group", children=[
                    html.Span("Exercice", className="controls-label"),
                    dcc.Dropdown(
                        id="year-dropdown",
                        options=[{"label": f"Année {y}", "value": y} for y in years],
                        value=max(years), clearable=False,
                        style={"width": "150px"},
                    ),
                ]),
                html.Div(className="controls-divider"),
                html.Div(className="controls-group", children=[
                    html.Span("Banque", className="controls-label"),
                    dcc.Dropdown(
                        id="bank-dropdown",
                        options=[{"label": b, "value": b} for b in sorted(df["Sigle"].unique())],
                        multi=True, placeholder="Toutes",
                        style={"width": "260px"},
                    ),
                ]),
                html.Div(className="controls-divider"),
                html.Div(className="controls-group", children=[
                    html.Span("Indicateur", className="controls-label"),
                    dcc.Dropdown(
                        id="indicator-dropdown",
                        options=[{"label": k, "value": k} for k in INDICATOR_TYPES.keys()],
                        multi=True, placeholder="Tous",
                        style={"width": "280px"},
                    ),
                ]),
            ]),

            # Ligne 2 : Export PDF
            html.Div(className="controls-row", children=[
                html.Div(className="controls-group", children=[
                    html.Span("Rapport PDF", className="controls-label"),
                    dcc.Dropdown(
                        id="pdf-bank-dropdown",
                        options=[{"label": "Secteur complet", "value": ""}] +
                                [{"label": b, "value": b} for b in sorted(df["Sigle"].unique())],
                        value="", clearable=False,
                        style={"width": "200px"},
                    ),
                    html.Span("Sélectionner une banque ou exporter le secteur entier",
                              style={"fontFamily": "'Space Mono', monospace", "fontSize": "9px",
                                     "color": "var(--text-muted)", "fontStyle": "italic", "marginLeft": "8px"}),
                ]),
                html.Div(style={"flex": "1"}),  # spacer
                html.Button("⬇  Télécharger le Rapport PDF", id="btn-download", className="btn-download-custom"),
            ]),

        ]),
        dcc.Download(id="download-report"),

        # Ticker
        make_ticker(),

        # ── KPI GRID ──
        html.Div([html.Div("Indicateurs", className="section-title"), html.Div(className="section-line")]),
        # Ligne 1 — toujours visible : infos structurelles
        dbc.Row([
            dbc.Col(make_kpi_card("🏦", "Banques Actives", "kpi-banks",     100),       md=3, sm=6),
            dbc.Col(make_kpi_card("📍", "Agences",         "kpi-agencies",  200),       md=3, sm=6),
            dbc.Col(make_kpi_card("👤", "Comptes",         "kpi-accounts",  300),       md=3, sm=6),
            # placeholder pour aligner
            dbc.Col(md=3, sm=6),
        ], className="g-2 mb-2"),
        # Ligne 2 — Bilan / Emplois / Ressources / Résultat
        dbc.Row([
            html.Div(id="section-kpi-bilan",      className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("📊", "Total Bilan",  "kpi-assets",    500, True)),
            html.Div(id="section-kpi-emploi",     className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("💳", "Emplois",      "kpi-loans",     700)),
            html.Div(id="section-kpi-ressources", className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("🏧", "Ressources",   "kpi-resources", 600)),
            html.Div(id="section-kpi-resultat",   className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("💰", "Résultat Net", "kpi-profit",    400, True)),
        ], className="g-2 mb-2"),
        # Ligne 3 — Fonds Propres / Ratios
        dbc.Row([
            html.Div(id="section-kpi-fp",          className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("🏛️", "Fonds Propres",      "kpi-fonds-propres", 1000, True)),
            html.Div(id="section-kpi-ratios-roa",  className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("📈", "ROA Moyen",          "kpi-roa",           800,  True)),
            html.Div(id="section-kpi-ratios-roe",  className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("📐", "ROE Moyen",          "kpi-roe",           1100, True)),
            html.Div(id="section-kpi-ratios-ldr",  className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("⚖️", "Ratio Prêts/Dépôts", "kpi-ldr",           900,  True)),
            html.Div(id="section-kpi-ratios-solv", className="col-md-3 col-sm-6 col-12 mb-2",
                     children=make_kpi_card("🛡️", "Solvabilité Moy.", "kpi-solvabilite", 1200, True)),
        ], className="g-2 mb-3"),

        # ── Performance ──
        html.Div(id="section-performance", children=[
            html.Div([html.Div("Performance", className="section-title"), html.Div(className="section-line")]),
            dbc.Row([
                dbc.Col(make_chart_card("RESULTAT NET / INDICATEUR PAR BANQUE", "Filtre selon le type d'indicateur selectionne", "bank-performance"), md=8),
                dbc.Col(make_chart_card("PARTS DE MARCHE", "Distribution du total bilan", "market-share"), md=4),
            ], className="g-0"),
        ]),

        # ── Evolution ──
        html.Div([html.Div("Evolution", className="section-title"), html.Div(className="section-line")]),
        dbc.Row([
            html.Div(
                id="section-evolution-resultat",
                className="col-md-6 col-12",
                children=make_chart_card("EVOLUTION DU SECTEUR", "Resultat net agrege sur la periode", "sector-evolution"),
            ),
            html.Div(
                id="section-evolution-bilan",
                className="col-md-6 col-12",
                children=make_chart_card("CROISSANCE DU BILAN", "Total actifs sectoriels", "assets-evolution"),
            ),
        ], className="g-0"),

        # ── Analyse ──
        html.Div(id="section-analyse-bilan", children=[
            html.Div([html.Div("Analyse — Bilan", className="section-title"), html.Div(className="section-line")]),
            dbc.Row([
                dbc.Col(make_chart_card("TOP BANQUES PAR ACTIFS", "Classement selon le total bilan", "top-banks"), md=6),
                dbc.Col(make_chart_card("CLASSEMENT DES BANQUES", "Ranking selon le resultat net", "ranking-banks"), md=6),
            ], className="g-0"),
        ]),
        html.Div(id="section-analyse-ratios", children=[
            html.Div([html.Div("Analyse — Ratios", className="section-title"), html.Div(className="section-line")]),
            dbc.Row([
                dbc.Col(make_chart_card("RETOUR SUR ACTIFS (ROA)", "Efficacite operationnelle par banque", "roa-banks"), md=6),
            ], className="g-0"),
        ]),
        html.Div(id="section-analyse-emploi-ressources", children=[
            html.Div([html.Div("Analyse — Emplois / Ressources", className="section-title"), html.Div(className="section-line")]),
            dbc.Row([
                dbc.Col(make_chart_card("EMPLOIS vs RESSOURCES", "Relation prets / depots", "loan-vs-resource"), md=6),
                dbc.Col(make_chart_card("PROFIT vs ACTIFS", "Correlation rentabilite / taille", "profit-assets"), md=6),
            ], className="g-0"),
        ]),

        # ── Fonds Propres & Ratios (nouveaux) ──
        html.Div(id="section-fp-ratios", children=[
            html.Div([html.Div("Fonds Propres & Ratios", className="section-title"), html.Div(className="section-line")]),
            dbc.Row([
                dbc.Col(make_chart_card("FONDS PROPRES PAR BANQUE", "Capitalisation et solidite bilancielle", "fonds-propres-chart"), md=6),
                dbc.Col(make_chart_card("ROE PAR BANQUE", "Rentabilite des fonds propres", "roe-chart"), md=6),
            ], className="g-0"),
            dbc.Row([
                dbc.Col(make_chart_card("RATIO DE SOLVABILITE", "Fonds Propres / Total Actifs — seuil 8% UEMOA", "solvabilite-chart"), md=6),
                dbc.Col(make_chart_card("MARGE NETTE D'INTERET (NIM)", "Rendement des emplois par banque", "nim-chart"), md=6),
            ], className="g-0"),
            dbc.Row([
                dbc.Col(make_chart_card("RADAR — PROFIL FINANCIER", "Vue synthetique multi-ratios par banque (valeurs normalisees)", "radar-chart"), md=12),
            ], className="g-0"),
        ]),

        # ── Map ──
        html.Div([html.Div("Geographie", className="section-title"), html.Div(className="section-line")]),
        make_chart_card("CARTOGRAPHIE BANCAIRE", "Repartition geographique — poids par total bilan", "map-banks"),
    ]),

    # FOOTER
    html.Div([
        html.Span("BANKING SENEGAL"),
        html.Span("◆", className="footer-diamond"),
        html.Span("Tableau de Bord Analytique"),
        html.Span("◆", className="footer-diamond"),
        html.Span("SECTEUR FINANCIER UEMOA"),
    ], className="dashboard-footer"),

], style={"minHeight": "100vh"})

# ==============================
# CALLBACKS
# ==============================

@app.callback(
    Output("kpi-banks",          "children"),
    Output("kpi-agencies",       "children"),
    Output("kpi-accounts",       "children"),
    Output("kpi-profit",         "children"),
    Output("kpi-assets",         "children"),
    Output("kpi-resources",      "children"),
    Output("kpi-loans",          "children"),
    Output("kpi-roa",            "children"),
    Output("kpi-ldr",            "children"),
    Output("kpi-fonds-propres",  "children"),
    Output("kpi-roe",            "children"),
    Output("kpi-solvabilite",    "children"),
    Input("year-dropdown",       "value"),
)
def update_kpis(year):
    d         = df[df["ANNEE"] == year]
    banks     = d["Sigle"].nunique()
    agencies  = int(d["AGENCE"].sum())
    accounts  = int(d["COMPTE"].sum())
    profit    = int(d["RESULTAT.NET"].sum())
    assets    = int(d["BILAN"].sum())
    resources = int(d["RESSOURCES"].sum())
    loans     = int(d["EMPLOI"].sum())
    roa       = round(d["ROA"].mean() * 100, 2)
    ldr       = round((loans / resources) * 100, 2) if resources != 0 else 0
    fp        = int(d["FONDS_PROPRES"].sum())
    roe       = round(d["ROE"].mean() * 100, 2)
    solv      = round(d["SOLVABILITE"].mean() * 100, 2)

    def fmt(n):
        if abs(n) >= 1_000_000_000: return f"{n/1_000_000_000:.1f}B"
        if abs(n) >= 1_000_000:     return f"{n/1_000_000:.0f}M"
        if abs(n) >= 1_000:         return f"{n/1_000:.0f}K"
        return str(n)

    return (banks, fmt(agencies), fmt(accounts), fmt(profit),
            fmt(assets), fmt(resources), fmt(loans),
            f"{roa} %", f"{ldr} %", fmt(fp), f"{roe} %", f"{solv} %")


@app.callback(
    Output("bank-performance", "figure"),
    Input("year-dropdown",     "value"),
    Input("bank-dropdown",     "value"),
    Input("indicator-dropdown","value"),
)
def update_bar(year, banks, indicators):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]

    # Déterminer les colonnes à afficher selon le filtre indicateur
    if indicators:
        cols = []
        for ind in indicators:
            cols.extend(INDICATOR_TYPES.get(ind, []))
        # Garder uniquement les colonnes qui existent dans le df
        cols = [c for c in cols if c in d.columns]
    else:
        cols = ["RESULTAT.NET"]

    if not cols:
        cols = ["RESULTAT.NET"]

    # Si plusieurs colonnes, afficher une barre groupée par colonne
    d = d.sort_values(cols[0], ascending=False)
    fig = go.Figure()
    for col in cols:
        for i, (_, row) in enumerate(d.iterrows()):
            c = ACCENT_COLORS[i % len(ACCENT_COLORS)]
            fig.add_trace(go.Bar(
                x=[row["Sigle"]], y=[row[col]], name=f"{row['Sigle']} — {col}",
                marker=dict(color=c, opacity=0.85, line=dict(color=c, width=1)),
                hovertemplate=f"<b>{row['Sigle']}</b><br>{col}: %{{y:,.2f}}<extra></extra>",
            ))
    fig.update_layout(showlegend=len(cols) > 1, barmode="group")
    return apply_theme(fig)


@app.callback(Output("sector-evolution", "figure"), Input("year-dropdown", "value"))
def update_line(year):
    d = df.groupby("ANNEE")["RESULTAT.NET"].sum().reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=d["ANNEE"], y=d["RESULTAT.NET"], mode="lines+markers",
        line=dict(color="#f5a623", width=2.5),
        marker=dict(color="#f5a623", size=8, symbol="diamond", line=dict(color="#fff", width=1.5)),
        fill="tozeroy", fillcolor="rgba(245,166,35,0.06)",
        hovertemplate="<b>%{x}</b><br>Resultat: %{y:,.0f}<extra></extra>",
    ))
    return apply_theme(fig)


@app.callback(
    Output("top-banks", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_top(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    d = d.sort_values("BILAN", ascending=True)
    fig = go.Figure(go.Bar(
        x=d["BILAN"], y=d["Sigle"], orientation="h",
        marker=dict(
            color=d["BILAN"],
            colorscale=[[0, "#2d1f08"], [0.5, "#e8704a"], [1, "#f5a623"]],
            line=dict(color="rgba(245,166,35,0.3)", width=1),
        ),
        hovertemplate="<b>%{y}</b><br>Bilan: %{x:,.0f}<extra></extra>",
    ))
    return apply_theme(fig)


@app.callback(
    Output("market-share", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_market(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    fig = go.Figure(go.Pie(
        labels=d["Sigle"], values=d["BILAN"], hole=0.55,
        marker=dict(colors=ACCENT_COLORS, line=dict(color="#0a0704", width=3)),
        textfont=dict(family="'Space Mono', monospace", size=10),
        hovertemplate="<b>%{label}</b><br>Part: %{percent}<br>Bilan: %{value:,.0f}<extra></extra>",
    ))
    fig.update_layout(annotations=[dict(
        text="BILAN", x=0.5, y=0.5, showarrow=False,
        font_size=14, font_family="'Bebas Neue', sans-serif", font_color="#f5a623",
    )])
    return apply_theme(fig)


@app.callback(
    Output("map-banks", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_map(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    fig = px.scatter_mapbox(
        d, lat="lat", lon="lon", size="BILAN", hover_name="Sigle",
        color="Sigle", color_discrete_sequence=ACCENT_COLORS,
        mapbox_style="carto-darkmatter",
        zoom=12, center=dict(lat=14.71, lon=-17.46), size_max=50,
    )
    fig.update_traces(
        marker=dict(opacity=0.85),
        hovertemplate="<b>%{hovertext}</b><br>Bilan: %{marker.size:,.0f}<extra></extra>",
    )
    apply_theme(fig)
    fig.update_layout(height=420)
    return fig


@app.callback(
    Output("loan-vs-resource", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_scatter(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    fig = px.scatter(
        d, x="RESSOURCES", y="EMPLOI", size="BILAN",
        color="Sigle", color_discrete_sequence=ACCENT_COLORS,
        hover_name="Sigle", size_max=60,
    )
    fig.update_traces(
        marker=dict(opacity=0.8, line=dict(width=1, color="rgba(255,255,255,0.2)")),
        hovertemplate="<b>%{hovertext}</b><br>Ressources: %{x:,.0f}<br>Emplois: %{y:,.0f}<extra></extra>",
    )
    fig.update_xaxes(type="linear")
    fig.update_yaxes(type="linear")
    return apply_theme(fig)


@app.callback(
    Output("roa-banks", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_roa(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    d = d.sort_values("ROA", ascending=False)
    fig = go.Figure()
    for i, (_, row) in enumerate(d.iterrows()):
        c = ACCENT_COLORS[i % len(ACCENT_COLORS)]
        fig.add_trace(go.Bar(
            x=[row["Sigle"]], y=[row["ROA"]], name=row["Sigle"],
            marker=dict(color=c, opacity=0.85, line=dict(color=c, width=1)),
            hovertemplate=f"<b>{row['Sigle']}</b><br>ROA: %{{y:.2%}}<extra></extra>",
        ))
    fig.update_layout(showlegend=False)
    return apply_theme(fig)


@app.callback(Output("assets-evolution", "figure"), Input("year-dropdown", "value"))
def update_assets(year):
    d = df.groupby("ANNEE")["BILAN"].sum().reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=d["ANNEE"], y=d["BILAN"], mode="lines+markers",
        line=dict(color="#4ac8e8", width=2.5),
        marker=dict(color="#4ac8e8", size=8, symbol="circle", line=dict(color="#fff", width=1.5)),
        fill="tozeroy", fillcolor="rgba(74,200,232,0.06)",
        hovertemplate="<b>%{x}</b><br>Bilan Total: %{y:,.0f}<extra></extra>",
    ))
    return apply_theme(fig)


@app.callback(
    Output("profit-assets", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_profit_assets(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    fig = px.scatter(
        d, x="BILAN", y="RESULTAT.NET", size="EMPLOI",
        color="Sigle", color_discrete_sequence=ACCENT_COLORS,
        hover_name="Sigle", size_max=60,
    )
    fig.update_traces(
        marker=dict(opacity=0.8, line=dict(width=1, color="rgba(255,255,255,0.2)")),
        hovertemplate="<b>%{hovertext}</b><br>Bilan: %{x:,.0f}<br>Resultat Net: %{y:,.0f}<extra></extra>",
    )
    return apply_theme(fig)


@app.callback(
    Output("ranking-banks", "figure"),
    Input("year-dropdown",  "value"),
    Input("bank-dropdown",  "value"),
)
def update_ranking(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    d = d.sort_values("RESULTAT.NET", ascending=False)
    fig = px.bar(
        d, x="RESULTAT.NET", y="Sigle", orientation="h",
        color="Sigle", color_discrete_sequence=ACCENT_COLORS,
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    return apply_theme(fig)


# ── NOUVEAUX callbacks : Fonds Propres & Ratios ──

@app.callback(
    Output("fonds-propres-chart", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_fonds_propres(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    d = d.sort_values("FONDS_PROPRES", ascending=True)
    fig = go.Figure(go.Bar(
        x=d["FONDS_PROPRES"], y=d["Sigle"], orientation="h",
        marker=dict(
            color=d["FONDS_PROPRES"],
            colorscale=[[0, "#2d1f08"], [0.5, "#7ed48a"], [1, "#4ac8e8"]],
            line=dict(color="rgba(74,200,232,0.3)", width=1),
        ),
        hovertemplate="<b>%{y}</b><br>Fonds Propres: %{x:,.0f}<extra></extra>",
    ))
    return apply_theme(fig)


@app.callback(
    Output("roe-chart", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_roe(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    d = d.sort_values("ROE", ascending=False)
    fig = go.Figure()
    for i, (_, row) in enumerate(d.iterrows()):
        c = ACCENT_COLORS[i % len(ACCENT_COLORS)]
        fig.add_trace(go.Bar(
            x=[row["Sigle"]], y=[row["ROE"]], name=row["Sigle"],
            marker=dict(color=c, opacity=0.85, line=dict(color=c, width=1)),
            hovertemplate=f"<b>{row['Sigle']}</b><br>ROE: %{{y:.2%}}<extra></extra>",
        ))
    fig.update_layout(showlegend=False)
    return apply_theme(fig)


@app.callback(
    Output("solvabilite-chart", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_solvabilite(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    d = d.sort_values("SOLVABILITE", ascending=False)
    fig = go.Figure()
    for i, (_, row) in enumerate(d.iterrows()):
        c = ACCENT_COLORS[i % len(ACCENT_COLORS)]
        fig.add_trace(go.Bar(
            x=[row["Sigle"]], y=[row["SOLVABILITE"]], name=row["Sigle"],
            marker=dict(color=c, opacity=0.85, line=dict(color=c, width=1)),
            hovertemplate=f"<b>{row['Sigle']}</b><br>Solvabilite: %{{y:.2%}}<extra></extra>",
        ))
    # Ligne de référence seuil 8% UEMOA
    fig.add_hline(
        y=0.08, line_dash="dot", line_color="rgba(245,166,35,0.6)",
        annotation_text="Seuil 8% UEMOA", annotation_font_color="#f5a623",
    )
    fig.update_layout(showlegend=False)
    return apply_theme(fig)


@app.callback(
    Output("nim-chart", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_nim(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]
    d = d.sort_values("NIM", ascending=False)
    fig = go.Figure()
    for i, (_, row) in enumerate(d.iterrows()):
        c = ACCENT_COLORS[i % len(ACCENT_COLORS)]
        fig.add_trace(go.Bar(
            x=[row["Sigle"]], y=[row["NIM"]], name=row["Sigle"],
            marker=dict(color=c, opacity=0.85, line=dict(color=c, width=1)),
            hovertemplate=f"<b>{row['Sigle']}</b><br>NIM: %{{y:.2%}}<extra></extra>",
        ))
    fig.update_layout(showlegend=False)
    return apply_theme(fig)


@app.callback(
    Output("radar-chart", "figure"),
    Input("year-dropdown", "value"),
    Input("bank-dropdown", "value"),
)
def update_radar(year, banks):
    d = df[df["ANNEE"] == year]
    if banks:
        d = d[d["Sigle"].isin(banks)]

    categories = ["ROA", "ROE", "LDR", "SOLVABILITE", "NIM"]
    labels     = ["ROA", "ROE", "LDR", "Solvabilité", "NIM"]

    fig = go.Figure()
    for i, (_, row) in enumerate(d.iterrows()):
        # Normalisation min-max pour comparaison équitable entre ratios
        vals = []
        for col in categories:
            col_min = df[col].min()
            col_max = df[col].max()
            rng = col_max - col_min if col_max != col_min else 1
            vals.append((row[col] - col_min) / rng)
        vals_closed   = vals + [vals[0]]
        labels_closed = labels + [labels[0]]
        c = ACCENT_COLORS[i % len(ACCENT_COLORS)]
        # Remplissage transparent
        fig.add_trace(go.Scatterpolar(
            r=vals_closed, theta=labels_closed,
            fill="toself", name=row["Sigle"],
            line=dict(color=c, width=2),
            opacity=0.2,
            showlegend=False,
        ))
        # Contour net avec légende
        fig.add_trace(go.Scatterpolar(
            r=vals_closed, theta=labels_closed,
            mode="lines+markers", name=row["Sigle"],
            line=dict(color=c, width=2),
            marker=dict(color=c, size=6),
            showlegend=True,
        ))

    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True, range=[0, 1],
                gridcolor="rgba(255,200,100,0.1)",
                tickfont=dict(color="#8a7f6e", size=9),
                showticklabels=False,
            ),
            angularaxis=dict(
                gridcolor="rgba(255,200,100,0.1)",
                tickfont=dict(color="#e2d9c5", size=11),
            ),
        ),
        showlegend=True,
        height=450,
    )
    return apply_theme(fig)


# ── VISIBILITÉ DES SECTIONS selon le filtre indicateur ──

# Mapping : indicateur → liste des section-ids à afficher
INDICATOR_SECTION_MAP = {
    "Bilan":             ["section-kpi-bilan", "section-analyse-bilan", "section-evolution-bilan"],
    "Emplois":           ["section-kpi-emploi", "section-analyse-emploi-ressources"],
    "Ressources":        ["section-kpi-ressources", "section-analyse-emploi-ressources"],
    "Fonds Propres":     ["section-kpi-fp", "section-fp-ratios"],
    "Résultat Net":      ["section-kpi-resultat", "section-performance", "section-evolution-resultat"],
    "Ratios Financiers": ["section-kpi-ratios-roa", "section-kpi-ratios-ldr", "section-kpi-ratios-roe", "section-kpi-ratios-solv", "section-analyse-ratios", "section-fp-ratios"],
}

ALL_SECTIONS = [
    "section-kpi-bilan", "section-kpi-emploi", "section-kpi-ressources",
    "section-kpi-resultat", "section-kpi-fp",
    "section-kpi-ratios-roa", "section-kpi-ratios-ldr", "section-kpi-ratios-roe", "section-kpi-ratios-solv",
    "section-performance", "section-evolution-resultat", "section-evolution-bilan",
    "section-analyse-bilan", "section-analyse-ratios", "section-analyse-emploi-ressources",
    "section-fp-ratios",
]

@app.callback(
    *[Output(sec_id, "style") for sec_id in ALL_SECTIONS],
    Input("indicator-dropdown", "value"),
)
def update_section_visibility(indicators):
    show    = {"display": "block"}
    hide    = {"display": "none"}

    if not indicators:
        # Aucun filtre → tout afficher
        return tuple(show for _ in ALL_SECTIONS)

    # Collecter les sections à afficher
    visible = set()
    for ind in indicators:
        visible.update(INDICATOR_SECTION_MAP.get(ind, []))

    return tuple(show if sec_id in visible else hide for sec_id in ALL_SECTIONS)


# ── DOWNLOAD PDF ──

@app.callback(
    Output("download-report", "data"),
    Input("btn-download",     "n_clicks"),
    State("year-dropdown",    "value"),
    State("pdf-bank-dropdown","value"),
    prevent_initial_call=True,
)
def download_report(n_clicks, year, pdf_bank):
    bank      = pdf_bank if pdf_bank else None
    pdf_bytes = generate_pdf_report(year, bank)
    filename  = f"rapport_bancaire_{year}{'_' + bank if bank else '_secteur'}.pdf"
    return dcc.send_bytes(pdf_bytes, filename)


# ==============================
# RUN
# ==============================

if __name__ == "__main__":
    server.run(debug=True)