import dash
from dash import html
from server import server

energy_app = dash.Dash(
    __name__,
    server=server,
    url_base_pathname="/energy/"
)

energy_app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Bebas+Neue&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
        <style>
:root {
    --gold:        #f5a623;
    --gold-light:  #ffd780;
    --gold-dim:    rgba(245,166,35,0.12);
    --energy:      #4ac8e8;
    --energy-dim:  rgba(74,200,232,0.10);
    --deep:        #0a0704;
    --dark:        #100d08;
    --card-bg:     rgba(255,255,255,0.03);
    --card-border: rgba(245,166,35,0.18);
    --text:        #e2d9c5;
    --muted:       #8a7f6e;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
    background: var(--deep);
    background-image:
        radial-gradient(ellipse 70% 50% at 50% -10%, rgba(74,200,232,0.10) 0%, transparent 55%),
        radial-gradient(ellipse 50% 40% at 90% 90%,  rgba(245,166,35,0.08) 0%, transparent 50%),
        radial-gradient(ellipse 40% 40% at 5%  70%,  rgba(74,200,232,0.05) 0%, transparent 50%);
    font-family: 'Cormorant Garamond', serif;
    color: var(--text);
    min-height: 100vh;
    overflow-x: hidden;
}

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--dark); }
::-webkit-scrollbar-thumb { background: var(--energy); border-radius: 3px; }

/* TOP LINE */
.top-line {
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--energy), var(--gold-light), var(--energy), transparent);
    animation: lineGlow 4s ease-in-out infinite;
}
@keyframes lineGlow {
    0%,100% { opacity: 0.5; }
    50%      { opacity: 1; }
}

/* HEADER */
.page-header {
    position: relative;
    padding: 70px 0 50px;
    text-align: center;
    overflow: hidden;
}
.page-header::after {
    content: '';
    position: absolute;
    bottom: 0; left: 50%; transform: translateX(-50%);
    width: 500px; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(74,200,232,0.3), transparent);
}

.eyebrow {
    font-family: 'Space Mono', monospace;
    font-size: 10px; letter-spacing: 6px;
    color: var(--energy);
    text-transform: uppercase;
    margin-bottom: 20px;
    display: flex; align-items: center; justify-content: center; gap: 16px;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.2s;
}
.eyebrow::before, .eyebrow::after {
    content: ''; width: 40px; height: 1px;
    background: linear-gradient(90deg, transparent, var(--energy));
}
.eyebrow::after { background: linear-gradient(90deg, var(--energy), transparent); }

.page-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(54px, 8vw, 96px);
    letter-spacing: 8px; line-height: 0.95;
    color: #fff;
    opacity: 0; animation: fadeUp 0.9s ease forwards 0.4s;
}
.page-title .accent { color: var(--energy); }
.page-title .gold   { color: var(--gold); }

.page-subtitle-line {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(18px, 3vw, 30px);
    letter-spacing: 10px;
    color: var(--muted);
    margin-top: 4px;
    opacity: 0; animation: fadeUp 0.9s ease forwards 0.55s;
}

/* ORNAMENT */
.ornament {
    display: flex; align-items: center; justify-content: center;
    gap: 14px; margin: 26px 0 16px;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.7s;
}
.orn-line { width: 70px; height: 1px; background: linear-gradient(90deg, transparent, rgba(74,200,232,0.35)); }
.orn-line.r { background: linear-gradient(90deg, rgba(74,200,232,0.35), transparent); }
.orn-diamond {
    width: 7px; height: 7px; background: var(--energy);
    transform: rotate(45deg);
    box-shadow: 0 0 12px var(--energy), 0 0 30px rgba(74,200,232,0.3);
    animation: pulse 2.5s ease-in-out infinite;
}
.orn-dot { width: 3px; height: 3px; background: rgba(74,200,232,0.35); border-radius: 50%; }
@keyframes pulse {
    0%,100% { box-shadow: 0 0 10px var(--energy); }
    50%      { box-shadow: 0 0 24px var(--energy), 0 0 50px rgba(74,200,232,0.4); }
}

.page-desc {
    font-size: 17px; font-style: italic; color: var(--muted);
    max-width: 520px; margin: 16px auto 0; line-height: 1.7;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.85s;
}

/* NAV BACK */
.nav-back {
    position: absolute; top: 28px; left: 32px;
    font-family: 'Space Mono', monospace;
    font-size: 9px; letter-spacing: 3px;
    color: var(--muted); text-decoration: none; text-transform: uppercase;
    display: flex; align-items: center; gap: 10px;
    transition: color 0.3s ease;
    opacity: 0; animation: fadeUp 0.6s ease forwards 0.1s;
}
.nav-back::before {
    content: '';
    width: 20px; height: 1px; background: var(--muted);
    transition: width 0.3s ease, background 0.3s ease;
}
.nav-back:hover { color: var(--energy); }
.nav-back:hover::before { width: 32px; background: var(--energy); }

/* MAIN CONTENT */
.content {
    max-width: 960px; margin: 0 auto; padding: 60px 24px 100px;
}

/* COMING SOON CARD */
.coming-soon-wrap {
    display: flex; flex-direction: column; align-items: center; gap: 40px;
    opacity: 0; animation: fadeUp 0.9s ease forwards 1s;
}

.cs-card {
    width: 100%; max-width: 680px;
    border: 1px solid rgba(74,200,232,0.2);
    background: var(--card-bg);
    padding: 60px 48px;
    position: relative; overflow: hidden;
    text-align: center;
    backdrop-filter: blur(12px);
}
.cs-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, transparent, var(--energy), transparent);
    animation: lineGlow 3s ease-in-out infinite;
}
.cs-card::after {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse 60% 50% at 50% 0%, rgba(74,200,232,0.06), transparent 70%);
    pointer-events: none;
}

/* Big icon */
.cs-icon {
    font-size: 64px;
    display: block; margin-bottom: 28px;
    animation: float 4s ease-in-out infinite;
    filter: drop-shadow(0 0 20px rgba(74,200,232,0.4));
}
@keyframes float {
    0%,100% { transform: translateY(0); }
    50%      { transform: translateY(-10px); }
}

.cs-label {
    font-family: 'Space Mono', monospace;
    font-size: 9px; letter-spacing: 5px; color: var(--energy);
    text-transform: uppercase; margin-bottom: 16px;
}

.cs-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 42px; letter-spacing: 4px; color: #fff;
    margin-bottom: 18px;
}

.cs-text {
    font-size: 16px; font-style: italic;
    color: var(--muted); line-height: 1.75;
    max-width: 420px; margin: 0 auto 36px;
}

/* Progress bar */
.progress-wrap {
    margin: 0 auto; max-width: 340px;
}
.progress-label {
    display: flex; justify-content: space-between;
    font-family: 'Space Mono', monospace; font-size: 8px;
    letter-spacing: 2px; color: var(--muted);
    margin-bottom: 8px; text-transform: uppercase;
}
.progress-bar {
    height: 2px; background: rgba(255,255,255,0.06);
    position: relative; overflow: hidden;
}
.progress-fill {
    position: absolute; top: 0; left: 0; height: 100%;
    background: linear-gradient(90deg, var(--energy), var(--gold));
    width: 38%;
    animation: progressGlow 2s ease-in-out infinite alternate;
}
@keyframes progressGlow {
    from { box-shadow: none; }
    to   { box-shadow: 0 0 12px var(--energy); }
}

/* Indicators row */
.indicators {
    display: flex; gap: 1px;
    width: 100%; max-width: 680px;
}
.indicator {
    flex: 1;
    background: var(--card-bg);
    border: 1px solid rgba(74,200,232,0.12);
    padding: 24px 20px;
    text-align: center; position: relative; overflow: hidden;
    transition: border-color 0.3s ease, background 0.3s ease;
}
.indicator:hover {
    border-color: rgba(74,200,232,0.35);
    background: rgba(74,200,232,0.04);
}
.indicator::after {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(74,200,232,0.4), transparent);
    opacity: 0; transition: opacity 0.3s ease;
}
.indicator:hover::after { opacity: 1; }

.ind-icon { font-size: 22px; margin-bottom: 10px; }
.ind-value {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 26px; letter-spacing: 2px;
    color: var(--energy);
}
.ind-label {
    font-family: 'Space Mono', monospace;
    font-size: 8px; letter-spacing: 2px;
    color: var(--muted); text-transform: uppercase;
    margin-top: 4px;
}

/* Corner decorations */
.cs-card .corner-tl, .cs-card .corner-br {
    position: absolute; width: 16px; height: 16px;
}
.cs-card .corner-tl { top: 12px; left: 12px; border-top: 1px solid rgba(74,200,232,0.3); border-left: 1px solid rgba(74,200,232,0.3); }
.cs-card .corner-br { bottom: 12px; right: 12px; border-bottom: 1px solid rgba(74,200,232,0.3); border-right: 1px solid rgba(74,200,232,0.3); }

/* TICKER */
.ticker {
    background: rgba(74,200,232,0.05);
    border-top: 1px solid rgba(74,200,232,0.12);
    border-bottom: 1px solid rgba(74,200,232,0.12);
    padding: 10px 0; overflow: hidden;
    margin: 20px 0 0;
}
.ticker-inner {
    display: flex; gap: 60px;
    animation: ticker 28s linear infinite;
    white-space: nowrap;
    font-family: 'Space Mono', monospace;
    font-size: 10px; letter-spacing: 3px;
    color: var(--energy); opacity: 0.65;
}
@keyframes ticker {
    from { transform: translateX(0); }
    to   { transform: translateX(-50%); }
}
.tick-dot {
    display: inline-block; width: 4px; height: 4px;
    background: var(--energy); border-radius: 50%;
    margin-right: 10px; vertical-align: middle;
    animation: blink 2s ease-in-out infinite;
}
@keyframes blink { 0%,100% { opacity:1; } 50% { opacity:0.3; } }

/* FOOTER */
footer {
    text-align: center; padding: 20px;
    font-family: 'Space Mono', monospace; font-size: 9px;
    letter-spacing: 3px; color: rgba(138,127,110,0.45);
    border-top: 1px solid rgba(245,166,35,0.07);
}
footer span { color: rgba(74,200,232,0.35); margin: 0 10px; }

@keyframes fadeUp {
    from { opacity:0; transform:translateY(22px); }
    to   { opacity:1; transform:translateY(0); }
}

@media (max-width: 600px) {
    .indicators { flex-direction: column; }
    .cs-card { padding: 40px 24px; }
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

energy_app.title = "Secteur Énergie — Data Vision"

energy_app.layout = html.Div([

    html.Div(className="top-line"),

    # HEADER
    html.Div(className="page-header", children=[
        html.A("← Accueil", href="/", className="nav-back"),
        html.P("Sénégal & UEMOA", className="eyebrow"),
        html.H1(["SECTEUR ", html.Span("ÉNERGIE", className="accent")], className="page-title"),
        html.P("Analyse & Indicateurs", className="page-subtitle-line"),
        html.Div([
            html.Div(className="orn-line"),
            html.Div(className="orn-dot"),
            html.Div(className="orn-diamond"),
            html.Div(className="orn-dot"),
            html.Div(className="orn-line r"),
        ], className="ornament"),
        html.P(
            "Production, distribution et transition énergétique — données et tendances du marché sénégalais",
            className="page-desc"
        ),
    ]),

    # CONTENT
    html.Div(className="content", children=[
        html.Div(className="coming-soon-wrap", children=[

            # Coming soon card
            html.Div(className="cs-card", children=[
                html.Div(className="corner-tl"),
                html.Div(className="corner-br"),
                html.Span("⚡", className="cs-icon"),
                html.P("Tableau de bord", className="cs-label"),
                html.H2("EN CONSTRUCTION", className="cs-title"),
                html.P(
                    "Les données du secteur énergétique sont en cours d'intégration. "
                    "Le tableau de bord sera disponible prochainement avec des analyses "
                    "complètes sur la production et la distribution d'énergie.",
                    className="cs-text"
                ),
                html.Div([
                    html.Div([
                        html.Span("Progression"),
                        html.Span("38%"),
                    ], className="progress-label"),
                    html.Div(html.Div(className="progress-fill"), className="progress-bar"),
                ], className="progress-wrap"),
            ]),

            # Indicator cards
            html.Div(className="indicators", children=[
                html.Div([
                    html.Div("🔋", className="ind-icon"),
                    html.Div("SENELEC", className="ind-value"),
                    html.Div("Opérateur Principal", className="ind-label"),
                ], className="indicator"),
                html.Div([
                    html.Div("☀️", className="ind-icon"),
                    html.Div("2030", className="ind-value"),
                    html.Div("Objectif Mix Renouvelable", className="ind-label"),
                ], className="indicator"),
                html.Div([
                    html.Div("⚙️", className="ind-icon"),
                    html.Div("GW", className="ind-value"),
                    html.Div("Capacité Installée", className="ind-label"),
                ], className="indicator"),
                html.Div([
                    html.Div("🌿", className="ind-icon"),
                    html.Div("UEMOA", className="ind-value"),
                    html.Div("Zone de référence", className="ind-label"),
                ], className="indicator"),
            ]),

        ]),
    ]),

    # TICKER
    html.Div(className="ticker", children=[
        html.Div(className="ticker-inner", children=[
            html.Span([html.Span(className="tick-dot"), "SENELEC"]),
            html.Span([html.Span(className="tick-dot"), "ENERGIES RENOUVELABLES"]),
            html.Span([html.Span(className="tick-dot"), "SOLAR"]),
            html.Span([html.Span(className="tick-dot"), "GAZ NATUREL"]),
            html.Span([html.Span(className="tick-dot"), "TRANSITION ENERGETIQUE"]),
            html.Span([html.Span(className="tick-dot"), "PRODUCTION"]),
            html.Span([html.Span(className="tick-dot"), "DISTRIBUTION"]),
            html.Span([html.Span(className="tick-dot"), "DAKAR"]),
            html.Span([html.Span(className="tick-dot"), "UEMOA"]),
            # duplicate
            html.Span([html.Span(className="tick-dot"), "SENELEC"]),
            html.Span([html.Span(className="tick-dot"), "ENERGIES RENOUVELABLES"]),
            html.Span([html.Span(className="tick-dot"), "SOLAR"]),
            html.Span([html.Span(className="tick-dot"), "GAZ NATUREL"]),
            html.Span([html.Span(className="tick-dot"), "TRANSITION ENERGETIQUE"]),
            html.Span([html.Span(className="tick-dot"), "PRODUCTION"]),
            html.Span([html.Span(className="tick-dot"), "DISTRIBUTION"]),
            html.Span([html.Span(className="tick-dot"), "DAKAR"]),
            html.Span([html.Span(className="tick-dot"), "UEMOA"]),
        ]),
    ]),

    html.Footer([
        "DATA VISION",
        html.Span("◆"),
        "SECTEUR ÉNERGIE",
        html.Span("◆"),
        "SÉNÉGAL & UEMOA",
    ]),

])