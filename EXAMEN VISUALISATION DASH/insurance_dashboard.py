import dash
from dash import html
from server import server

insurance_app = dash.Dash(
    __name__,
    server=server,
    url_base_pathname="/insurance/"
)

insurance_app.index_string = """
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
    --gold:          #f5a623;
    --gold-light:    #ffd780;
    --gold-dim:      rgba(245,166,35,0.10);
    --shield:        #c97ef7;
    --shield-soft:   rgba(201,126,247,0.10);
    --shield-border: rgba(201,126,247,0.22);
    --deep:          #0a0704;
    --dark:          #100d08;
    --card-bg:       rgba(255,255,255,0.03);
    --text:          #e2d9c5;
    --muted:         #8a7f6e;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
    background: var(--deep);
    background-image:
        radial-gradient(ellipse 75% 55% at 50% -5%,  rgba(201,126,247,0.12) 0%, transparent 60%),
        radial-gradient(ellipse 45% 40% at 5%  80%,  rgba(201,126,247,0.06) 0%, transparent 50%),
        radial-gradient(ellipse 40% 35% at 95% 85%,  rgba(245,166,35,0.07) 0%, transparent 50%);
    font-family: 'Cormorant Garamond', serif;
    color: var(--text);
    min-height: 100vh;
    overflow-x: hidden;
}

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--dark); }
::-webkit-scrollbar-thumb { background: var(--shield); border-radius: 3px; }

/* TOP LINE */
.top-line {
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--shield), var(--gold-light), var(--shield), transparent);
    animation: lineGlow 4s ease-in-out infinite;
}
@keyframes lineGlow {
    0%,100% { opacity: 0.5; }
    50%      { opacity: 1; }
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
.nav-back:hover { color: var(--shield); }
.nav-back:hover::before { width: 32px; background: var(--shield); }

/* HEADER */
.page-header {
    position: relative;
    padding: 70px 0 50px;
    text-align: center; overflow: hidden;
}
.page-header::after {
    content: '';
    position: absolute; bottom: 0; left: 50%; transform: translateX(-50%);
    width: 500px; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(201,126,247,0.3), transparent);
}

.eyebrow {
    font-family: 'Space Mono', monospace;
    font-size: 10px; letter-spacing: 6px;
    color: var(--shield); text-transform: uppercase;
    margin-bottom: 20px;
    display: flex; align-items: center; justify-content: center; gap: 16px;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.2s;
}
.eyebrow::before, .eyebrow::after {
    content: ''; width: 40px; height: 1px;
    background: linear-gradient(90deg, transparent, var(--shield));
}
.eyebrow::after { background: linear-gradient(90deg, var(--shield), transparent); }

.page-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(54px, 8vw, 96px);
    letter-spacing: 8px; line-height: 0.95; color: #fff;
    opacity: 0; animation: fadeUp 0.9s ease forwards 0.4s;
}
.page-title .accent { color: var(--shield); }

.page-subtitle-line {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(18px, 3vw, 30px);
    letter-spacing: 10px; color: var(--muted);
    margin-top: 4px;
    opacity: 0; animation: fadeUp 0.9s ease forwards 0.55s;
}

/* ORNAMENT */
.ornament {
    display: flex; align-items: center; justify-content: center;
    gap: 14px; margin: 26px 0 16px;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.7s;
}
.orn-line     { width: 70px; height: 1px; background: linear-gradient(90deg, transparent, rgba(201,126,247,0.4)); }
.orn-line.r   { background: linear-gradient(90deg, rgba(201,126,247,0.4), transparent); }
.orn-diamond  {
    width: 7px; height: 7px; background: var(--shield);
    transform: rotate(45deg);
    box-shadow: 0 0 12px var(--shield), 0 0 30px rgba(201,126,247,0.3);
    animation: diamondPulse 2.5s ease-in-out infinite;
}
.orn-dot { width: 3px; height: 3px; background: rgba(201,126,247,0.4); border-radius: 50%; }
@keyframes diamondPulse {
    0%,100% { box-shadow: 0 0 10px var(--shield); }
    50%      { box-shadow: 0 0 24px var(--shield), 0 0 50px rgba(201,126,247,0.4); }
}

.page-desc {
    font-size: 17px; font-style: italic; color: var(--muted);
    max-width: 520px; margin: 16px auto 0; line-height: 1.7;
    opacity: 0; animation: fadeUp 0.8s ease forwards 0.85s;
}

/* CONTENT */
.content {
    max-width: 960px; margin: 0 auto; padding: 60px 24px 80px;
}

.coming-soon-wrap {
    display: flex; flex-direction: column; align-items: center; gap: 40px;
    opacity: 0; animation: fadeUp 0.9s ease forwards 1s;
}

/* MAIN CARD */
.cs-card {
    width: 100%; max-width: 680px;
    border: 1px solid var(--shield-border);
    background: var(--card-bg);
    padding: 60px 48px;
    position: relative; overflow: hidden;
    text-align: center;
    backdrop-filter: blur(12px);
}
.cs-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, transparent, var(--shield), transparent);
    animation: lineGlow 3s ease-in-out infinite;
}
.cs-card::after {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse 60% 50% at 50% 0%, rgba(201,126,247,0.06), transparent 70%);
    pointer-events: none;
}
.corner-tl, .corner-br {
    position: absolute; width: 16px; height: 16px;
}
.corner-tl { top: 12px; left: 12px; border-top: 1px solid var(--shield-border); border-left: 1px solid var(--shield-border); }
.corner-br { bottom: 12px; right: 12px; border-bottom: 1px solid var(--shield-border); border-right: 1px solid var(--shield-border); }

/* Shield SVG animation */
.cs-icon {
    font-size: 64px; display: block; margin-bottom: 28px;
    animation: float 4s ease-in-out infinite;
    filter: drop-shadow(0 0 20px rgba(201,126,247,0.5));
}
@keyframes float {
    0%,100% { transform: translateY(0) rotate(-1deg); }
    50%      { transform: translateY(-10px) rotate(1deg); }
}

.cs-label {
    font-family: 'Space Mono', monospace;
    font-size: 9px; letter-spacing: 5px; color: var(--shield);
    text-transform: uppercase; margin-bottom: 16px;
}
.cs-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 42px; letter-spacing: 4px; color: #fff;
    margin-bottom: 18px;
}
.cs-text {
    font-size: 16px; font-style: italic; color: var(--muted);
    line-height: 1.75; max-width: 420px; margin: 0 auto 36px;
}

/* Progress */
.progress-wrap { margin: 0 auto; max-width: 340px; }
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
    background: linear-gradient(90deg, var(--shield), var(--gold));
    width: 22%;
    animation: progressGlow 2s ease-in-out infinite alternate;
}
@keyframes progressGlow {
    from { box-shadow: none; }
    to   { box-shadow: 0 0 12px var(--shield); }
}

/* INDICATOR CARDS */
.indicators {
    display: grid; grid-template-columns: repeat(4, 1fr);
    gap: 1px; width: 100%; max-width: 680px;
    background: var(--shield-border);
    border: 1px solid var(--shield-border);
}
.indicator {
    background: var(--card-bg);
    padding: 24px 16px; text-align: center;
    position: relative; overflow: hidden;
    transition: background 0.3s ease;
}
.indicator::after {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(201,126,247,0.5), transparent);
    opacity: 0; transition: opacity 0.3s ease;
}
.indicator:hover { background: var(--shield-soft); }
.indicator:hover::after { opacity: 1; }

.ind-icon  { font-size: 22px; margin-bottom: 10px; }
.ind-value {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 24px; letter-spacing: 2px; color: var(--shield);
}
.ind-label {
    font-family: 'Space Mono', monospace;
    font-size: 7px; letter-spacing: 2px;
    color: var(--muted); text-transform: uppercase; margin-top: 4px;
}

/* PILLAR ROW */
.pillars {
    display: flex; gap: 1px;
    width: 100%; max-width: 680px;
    background: var(--shield-border);
    border: 1px solid var(--shield-border);
}
.pillar {
    flex: 1; background: var(--card-bg);
    padding: 28px 20px; text-align: left;
    position: relative; overflow: hidden;
    transition: background 0.3s ease;
}
.pillar::before {
    content: '';
    position: absolute; top: 0; left: 0; bottom: 0; width: 2px;
    background: linear-gradient(180deg, transparent, var(--shield), transparent);
    opacity: 0; transition: opacity 0.3s ease;
}
.pillar:hover { background: rgba(201,126,247,0.04); }
.pillar:hover::before { opacity: 1; }

.pillar-num {
    font-family: 'Space Mono', monospace;
    font-size: 8px; letter-spacing: 3px;
    color: rgba(201,126,247,0.4); margin-bottom: 12px;
}
.pillar-icon { font-size: 24px; margin-bottom: 10px; }
.pillar-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 18px; letter-spacing: 2px; color: #fff;
    margin-bottom: 6px;
}
.pillar-desc {
    font-size: 12px; font-style: italic;
    color: var(--muted); line-height: 1.5;
}

/* TICKER */
.ticker {
    background: rgba(201,126,247,0.04);
    border-top: 1px solid rgba(201,126,247,0.12);
    border-bottom: 1px solid rgba(201,126,247,0.12);
    padding: 10px 0; overflow: hidden; margin-top: 20px;
}
.ticker-inner {
    display: flex; gap: 60px;
    animation: ticker 28s linear infinite;
    white-space: nowrap;
    font-family: 'Space Mono', monospace;
    font-size: 10px; letter-spacing: 3px;
    color: var(--shield); opacity: 0.65;
}
@keyframes ticker {
    from { transform: translateX(0); }
    to   { transform: translateX(-50%); }
}
.tick-dot {
    display: inline-block; width: 4px; height: 4px;
    background: var(--shield); border-radius: 50%;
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
footer span { color: rgba(201,126,247,0.35); margin: 0 10px; }

@keyframes fadeUp {
    from { opacity:0; transform:translateY(22px); }
    to   { opacity:1; transform:translateY(0); }
}

@media (max-width: 640px) {
    .indicators { grid-template-columns: repeat(2, 1fr); }
    .pillars    { flex-direction: column; }
    .cs-card    { padding: 40px 20px; }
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

insurance_app.title = "Secteur Assurance — Data Vision"

insurance_app.layout = html.Div([

    html.Div(className="top-line"),

    # HEADER
    html.Div(className="page-header", children=[
        html.A("← Accueil", href="/", className="nav-back"),
        html.P("Sénégal & UEMOA", className="eyebrow"),
        html.H1(["SECTEUR ", html.Span("ASSURANCE", className="accent")], className="page-title"),
        html.P("Risques & Couverture", className="page-subtitle-line"),
        html.Div([
            html.Div(className="orn-line"),
            html.Div(className="orn-dot"),
            html.Div(className="orn-diamond"),
            html.Div(className="orn-dot"),
            html.Div(className="orn-line r"),
        ], className="ornament"),
        html.P(
            "Primes, sinistres et pénétration du marché assurantiel — "
            "analyse comparative des acteurs de la zone UEMOA",
            className="page-desc"
        ),
    ]),

    # CONTENT
    html.Div(className="content", children=[
        html.Div(className="coming-soon-wrap", children=[

            # Main card
            html.Div(className="cs-card", children=[
                html.Div(className="corner-tl"),
                html.Div(className="corner-br"),
                html.Span("🛡️", className="cs-icon"),
                html.P("Tableau de bord", className="cs-label"),
                html.H2("EN CONSTRUCTION", className="cs-title"),
                html.P(
                    "Les données du secteur des assurances sont en cours d'intégration. "
                    "Primes collectées, taux de sinistralité, parts de marché et ratios "
                    "de solvabilité seront bientôt disponibles.",
                    className="cs-text"
                ),
                html.Div([
                    html.Div([
                        html.Span("Progression"),
                        html.Span("22%"),
                    ], className="progress-label"),
                    html.Div(html.Div(className="progress-fill"), className="progress-bar"),
                ], className="progress-wrap"),
            ]),

            # KPI indicators
            html.Div(className="indicators", children=[
                html.Div([
                    html.Div("📋", className="ind-icon"),
                    html.Div("CIMA", className="ind-value"),
                    html.Div("Code Régulateur", className="ind-label"),
                ], className="indicator"),
                html.Div([
                    html.Div("💼", className="ind-icon"),
                    html.Div("VIE", className="ind-value"),
                    html.Div("Assurance Vie", className="ind-label"),
                ], className="indicator"),
                html.Div([
                    html.Div("🏥", className="ind-icon"),
                    html.Div("IARD", className="ind-value"),
                    html.Div("Non-Vie", className="ind-label"),
                ], className="indicator"),
                html.Div([
                    html.Div("📊", className="ind-icon"),
                    html.Div("UEMOA", className="ind-value"),
                    html.Div("Zone Référence", className="ind-label"),
                ], className="indicator"),
            ]),

            # Pillars of analysis
            html.Div(className="pillars", children=[
                html.Div([
                    html.Div("01", className="pillar-num"),
                    html.Div("💰", className="pillar-icon"),
                    html.Div("Primes", className="pillar-title"),
                    html.Div("Volume et croissance des primes collectées par segment et par acteur", className="pillar-desc"),
                ], className="pillar"),
                html.Div([
                    html.Div("02", className="pillar-num"),
                    html.Div("⚖️", className="pillar-icon"),
                    html.Div("Sinistralité", className="pillar-title"),
                    html.Div("Taux de sinistres, délais de règlement et ratio combiné", className="pillar-desc"),
                ], className="pillar"),
                html.Div([
                    html.Div("03", className="pillar-num"),
                    html.Div("🔍", className="pillar-icon"),
                    html.Div("Pénétration", className="pillar-title"),
                    html.Div("Taux de pénétration du marché et comparaison régionale UEMOA", className="pillar-desc"),
                ], className="pillar"),
            ]),

        ]),
    ]),

    # TICKER
    html.Div(className="ticker", children=[
        html.Div(className="ticker-inner", children=[
            html.Span([html.Span(className="tick-dot"), "ASSURANCE VIE"]),
            html.Span([html.Span(className="tick-dot"), "IARD"]),
            html.Span([html.Span(className="tick-dot"), "PRIMES"]),
            html.Span([html.Span(className="tick-dot"), "SINISTRALITE"]),
            html.Span([html.Span(className="tick-dot"), "CIMA"]),
            html.Span([html.Span(className="tick-dot"), "SOLVABILITE"]),
            html.Span([html.Span(className="tick-dot"), "PENETRATION"]),
            html.Span([html.Span(className="tick-dot"), "DAKAR"]),
            html.Span([html.Span(className="tick-dot"), "UEMOA"]),
            # duplicate
            html.Span([html.Span(className="tick-dot"), "ASSURANCE VIE"]),
            html.Span([html.Span(className="tick-dot"), "IARD"]),
            html.Span([html.Span(className="tick-dot"), "PRIMES"]),
            html.Span([html.Span(className="tick-dot"), "SINISTRALITE"]),
            html.Span([html.Span(className="tick-dot"), "CIMA"]),
            html.Span([html.Span(className="tick-dot"), "SOLVABILITE"]),
            html.Span([html.Span(className="tick-dot"), "PENETRATION"]),
            html.Span([html.Span(className="tick-dot"), "DAKAR"]),
            html.Span([html.Span(className="tick-dot"), "UEMOA"]),
        ]),
    ]),

    html.Footer([
        "DATA VISION",
        html.Span("◆"),
        "SECTEUR ASSURANCE",
        html.Span("◆"),
        "SÉNÉGAL & UEMOA",
    ]),

])