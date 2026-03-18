from flask import Flask

server = Flask(__name__)

@server.route("/")
def home():
    return """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Plateforme Data Visualisation</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Bebas+Neue&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --gold:       #f5a623;
            --gold-light: #ffd780;
            --gold-dim:   rgba(245,166,35,0.12);
            --deep:       #0a0704;
            --dark:       #100d08;
            --card-bg:    rgba(255,255,255,0.03);
            --card-border:rgba(245,166,35,0.18);
            --text:       #e2d9c5;
            --muted:      #8a7f6e;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            background: var(--deep);
            background-image:
                radial-gradient(ellipse 80% 60% at 50% -10%, rgba(245,166,35,0.13) 0%, transparent 60%),
                radial-gradient(ellipse 50% 40% at 10% 90%,  rgba(232,112,74,0.07) 0%, transparent 50%),
                radial-gradient(ellipse 40% 40% at 90% 80%,  rgba(74,200,232,0.05) 0%, transparent 50%);
            font-family: 'Cormorant Garamond', serif;
            color: var(--text);
            min-height: 100vh;
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
        }

        /* Scrollbar */
        ::-webkit-scrollbar { width: 5px; }
        ::-webkit-scrollbar-track { background: var(--dark); }
        ::-webkit-scrollbar-thumb { background: var(--gold); border-radius: 3px; }

        /* ── NOISE OVERLAY ── */
        body::before {
            content: '';
            position: fixed; inset: 0; z-index: 0; pointer-events: none;
            background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
            opacity: 0.4;
        }

        /* ── TOP LINE ── */
        .top-line {
            height: 2px;
            background: linear-gradient(90deg, transparent 0%, var(--gold) 40%, var(--gold-light) 50%, var(--gold) 60%, transparent 100%);
            animation: lineGlow 4s ease-in-out infinite;
        }
        @keyframes lineGlow {
            0%, 100% { opacity: 0.5; }
            50%       { opacity: 1; box-shadow: 0 0 20px var(--gold); }
        }

        /* ── MAIN WRAPPER ── */
        main {
            position: relative; z-index: 1;
            flex: 1;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 60px 24px 80px;
        }

        /* ── EYEBROW ── */
        .eyebrow {
            font-family: 'Space Mono', monospace;
            font-size: 10px;
            letter-spacing: 6px;
            color: var(--gold);
            text-transform: uppercase;
            margin-bottom: 20px;
            opacity: 0;
            animation: fadeUp 0.8s ease forwards 0.2s;
            display: flex;
            align-items: center;
            gap: 16px;
        }
        .eyebrow::before, .eyebrow::after {
            content: '';
            width: 40px; height: 1px;
            background: linear-gradient(90deg, transparent, var(--gold));
        }
        .eyebrow::after { background: linear-gradient(90deg, var(--gold), transparent); }

        /* ── TITLE ── */
        h1 {
            font-family: 'Bebas Neue', sans-serif;
            font-size: clamp(52px, 8vw, 100px);
            letter-spacing: 8px;
            line-height: 0.95;
            color: #fff;
            text-align: center;
            margin-bottom: 6px;
            opacity: 0;
            animation: fadeUp 0.9s ease forwards 0.4s;
        }
        h1 .accent { color: var(--gold); }

        .title-sub {
            font-family: 'Bebas Neue', sans-serif;
            font-size: clamp(28px, 4vw, 52px);
            letter-spacing: 10px;
            color: var(--muted);
            text-align: center;
            opacity: 0;
            animation: fadeUp 0.9s ease forwards 0.55s;
        }

        /* ── ORNAMENT ── */
        .ornament {
            display: flex; align-items: center; gap: 16px;
            margin: 28px 0 48px;
            opacity: 0;
            animation: fadeUp 0.8s ease forwards 0.7s;
        }
        .ornament-line { width: 80px; height: 1px; background: linear-gradient(90deg, transparent, rgba(245,166,35,0.4)); }
        .ornament-line.right { background: linear-gradient(90deg, rgba(245,166,35,0.4), transparent); }
        .ornament-diamond {
            width: 7px; height: 7px; background: var(--gold);
            transform: rotate(45deg);
            box-shadow: 0 0 10px var(--gold), 0 0 30px rgba(245,166,35,0.3);
            animation: diamondPulse 2.5s ease-in-out infinite;
        }
        @keyframes diamondPulse {
            0%, 100% { box-shadow: 0 0 10px var(--gold); }
            50%       { box-shadow: 0 0 20px var(--gold), 0 0 40px rgba(245,166,35,0.4); }
        }
        .ornament-small {
            width: 4px; height: 4px; background: rgba(245,166,35,0.4);
            transform: rotate(45deg); margin: 0 6px;
        }

        /* ── SUBTITLE ── */
        .subtitle {
            font-size: 17px;
            font-style: italic;
            color: var(--muted);
            text-align: center;
            max-width: 480px;
            line-height: 1.7;
            margin-bottom: 64px;
            opacity: 0;
            animation: fadeUp 0.8s ease forwards 0.85s;
        }

        /* ── CARDS GRID ── */
        .cards {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1px;
            width: 100%;
            max-width: 900px;
            background: var(--card-border);
            border: 1px solid var(--card-border);
            opacity: 0;
            animation: fadeUp 0.9s ease forwards 1s;
        }

        .card {
            position: relative;
            background: var(--card-bg);
            padding: 44px 32px 40px;
            text-decoration: none;
            color: var(--text);
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            overflow: hidden;
            transition: background 0.4s ease;
            backdrop-filter: blur(12px);
        }

        /* Hover background sweep */
        .card::before {
            content: '';
            position: absolute; inset: 0;
            background: linear-gradient(135deg, var(--gold-dim) 0%, transparent 70%);
            opacity: 0;
            transition: opacity 0.4s ease;
        }
        .card:hover::before { opacity: 1; }

        /* Top accent bar */
        .card::after {
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0; height: 2px;
            background: linear-gradient(90deg, var(--gold), transparent);
            transform: scaleX(0);
            transform-origin: left;
            transition: transform 0.5s cubic-bezier(0.23,1,0.32,1);
        }
        .card:hover::after { transform: scaleX(1); }

        .card:hover { background: rgba(255,255,255,0.055); }

        /* Card number */
        .card-num {
            font-family: 'Space Mono', monospace;
            font-size: 10px;
            letter-spacing: 3px;
            color: rgba(245,166,35,0.45);
            margin-bottom: 24px;
            position: relative; z-index: 1;
        }

        /* Card icon */
        .card-icon {
            font-size: 32px;
            margin-bottom: 20px;
            position: relative; z-index: 1;
            transition: transform 0.3s ease;
            filter: drop-shadow(0 0 8px rgba(245,166,35,0.3));
        }
        .card:hover .card-icon { transform: scale(1.1) translateY(-2px); }

        /* Card title */
        .card-title {
            font-family: 'Bebas Neue', sans-serif;
            font-size: 26px;
            letter-spacing: 3px;
            color: #fff;
            margin-bottom: 10px;
            position: relative; z-index: 1;
        }

        /* Card desc */
        .card-desc {
            font-size: 13px;
            font-style: italic;
            color: var(--muted);
            line-height: 1.6;
            margin-bottom: 28px;
            position: relative; z-index: 1;
            flex: 1;
        }

        /* Card CTA */
        .card-cta {
            display: flex;
            align-items: center;
            gap: 8px;
            font-family: 'Space Mono', monospace;
            font-size: 9px;
            letter-spacing: 3px;
            text-transform: uppercase;
            color: var(--gold);
            position: relative; z-index: 1;
            transition: gap 0.3s ease;
        }
        .card:hover .card-cta { gap: 14px; }
        .card-cta-arrow {
            width: 20px; height: 1px;
            background: var(--gold);
            position: relative;
            transition: width 0.3s ease;
        }
        .card:hover .card-cta-arrow { width: 32px; }
        .card-cta-arrow::after {
            content: '';
            position: absolute;
            right: 0; top: -3px;
            border: 3px solid transparent;
            border-left: 5px solid var(--gold);
        }

        /* Card corner deco */
        .card-corner {
            position: absolute;
            bottom: 16px; right: 16px;
            width: 20px; height: 20px;
            border-right: 1px solid rgba(245,166,35,0.2);
            border-bottom: 1px solid rgba(245,166,35,0.2);
            transition: all 0.3s ease;
        }
        .card:hover .card-corner {
            border-color: rgba(245,166,35,0.5);
            width: 28px; height: 28px;
        }

        /* ── STATS BAR ── */
        .stats {
            display: flex;
            gap: 48px;
            margin-top: 56px;
            opacity: 0;
            animation: fadeUp 0.8s ease forwards 1.2s;
        }
        .stat {
            text-align: center;
            position: relative;
        }
        .stat + .stat::before {
            content: '◆';
            position: absolute; left: -28px; top: 50%;
            transform: translateY(-50%);
            font-size: 6px; color: rgba(245,166,35,0.3);
        }
        .stat-value {
            font-family: 'Bebas Neue', sans-serif;
            font-size: 32px;
            letter-spacing: 2px;
            color: var(--gold);
        }
        .stat-label {
            font-family: 'Space Mono', monospace;
            font-size: 8px;
            letter-spacing: 2px;
            color: var(--muted);
            text-transform: uppercase;
            margin-top: 2px;
        }

        /* ── TICKER ── */
        .ticker {
            width: 100%;
            background: rgba(245,166,35,0.05);
            border-top: 1px solid rgba(245,166,35,0.15);
            border-bottom: 1px solid rgba(245,166,35,0.15);
            padding: 10px 0;
            overflow: hidden;
            margin-top: auto;
            position: relative; z-index: 1;
        }
        .ticker-inner {
            display: flex;
            gap: 60px;
            animation: ticker 25s linear infinite;
            white-space: nowrap;
            font-family: 'Space Mono', monospace;
            font-size: 10px;
            letter-spacing: 3px;
            color: var(--gold);
            opacity: 0.7;
        }
        @keyframes ticker {
            from { transform: translateX(0); }
            to   { transform: translateX(-50%); }
        }
        .tick-dot {
            display: inline-block;
            width: 4px; height: 4px;
            background: var(--gold); border-radius: 50%;
            margin-right: 10px;
            vertical-align: middle;
            animation: blink 2s ease-in-out infinite;
        }
        @keyframes blink {
            0%, 100% { opacity: 1; }
            50%       { opacity: 0.3; }
        }

        /* ── FOOTER ── */
        footer {
            position: relative; z-index: 1;
            text-align: center;
            padding: 20px;
            font-family: 'Space Mono', monospace;
            font-size: 9px;
            letter-spacing: 3px;
            color: rgba(138,127,110,0.5);
            border-top: 1px solid rgba(245,166,35,0.08);
        }
        footer span { color: rgba(245,166,35,0.4); margin: 0 10px; }

        /* ── ANIMATIONS ── */
        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(24px); }
            to   { opacity: 1; transform: translateY(0); }
        }

        /* ── RESPONSIVE ── */
        @media (max-width: 768px) {
            .cards { grid-template-columns: 1fr; }
            .stats { gap: 24px; flex-wrap: wrap; justify-content: center; }
            h1 { letter-spacing: 4px; }
        }
        @media (max-width: 500px) {
            .stats { display: none; }
        }
    </style>
</head>
<body>

    <div class="top-line"></div>

    <main>
        <p class="eyebrow">Sénégal &amp; UEMOA</p>

        <h1>DATA <span class="accent">VISION</span></h1>
        <p class="title-sub">Plateforme analytique</p>

        <div class="ornament">
            <div class="ornament-line"></div>
            <div class="ornament-small"></div>
            <div class="ornament-diamond"></div>
            <div class="ornament-small"></div>
            <div class="ornament-line right"></div>
        </div>

        <p class="subtitle">
            Tableaux de bord interactifs pour l'analyse sectorielle<br>
            de l'économie sénégalaise &amp; de la zone UEMOA
        </p>

        <div class="cards">

            <a href="/banking/" class="card">
                <div class="card-num">01 / 03</div>
                <div class="card-icon">🏦</div>
                <div class="card-title">Secteur Bancaire</div>
                <div class="card-desc">Performance, rentabilité et indicateurs clés des établissements financiers</div>
                <div class="card-cta">Explorer <div class="card-cta-arrow"></div></div>
                <div class="card-corner"></div>
            </a>

            <a href="/energy/" class="card">
                <div class="card-num">02 / 03</div>
                <div class="card-icon">⚡</div>
                <div class="card-title">Secteur Énergie</div>
                <div class="card-desc">Production, distribution et transition énergétique — données et tendances</div>
                <div class="card-cta">Explorer <div class="card-cta-arrow"></div></div>
                <div class="card-corner"></div>
            </a>

            <a href="/insurance/" class="card">
                <div class="card-num">03 / 03</div>
                <div class="card-icon">🛡️</div>
                <div class="card-title">Secteur Assurance</div>
                <div class="card-desc">Primes, sinistres et pénétration du marché assurantiel régional</div>
                <div class="card-cta">Explorer <div class="card-cta-arrow"></div></div>
                <div class="card-corner"></div>
            </a>

        </div>

        <div class="stats">
            <div class="stat">
                <div class="stat-value">3</div>
                <div class="stat-label">Secteurs</div>
            </div>
            <div class="stat">
                <div class="stat-value">UEMOA</div>
                <div class="stat-label">Zone</div>
            </div>
            <div class="stat">
                <div class="stat-value">LIVE</div>
                <div class="stat-label">Données</div>
            </div>
            <div class="stat">
                <div class="stat-value">2023</div>
                <div class="stat-label">Exercice</div>
            </div>
        </div>
    </main>

    <div class="ticker">
        <div class="ticker-inner">
            <span><span class="tick-dot"></span>SECTEUR BANCAIRE</span>
            <span><span class="tick-dot"></span>SECTEUR ENERGIE</span>
            <span><span class="tick-dot"></span>SECTEUR ASSURANCE</span>
            <span><span class="tick-dot"></span>DAKAR</span>
            <span><span class="tick-dot"></span>UEMOA</span>
            <span><span class="tick-dot"></span>BCEAO</span>
            <span><span class="tick-dot"></span>DATA VISUALISATION</span>
            <span><span class="tick-dot"></span>ANALYSE SECTORIELLE</span>
            <span><span class="tick-dot"></span>SENEGAL</span>
            <!-- duplicate for seamless loop -->
            <span><span class="tick-dot"></span>SECTEUR BANCAIRE</span>
            <span><span class="tick-dot"></span>SECTEUR ENERGIE</span>
            <span><span class="tick-dot"></span>SECTEUR ASSURANCE</span>
            <span><span class="tick-dot"></span>DAKAR</span>
            <span><span class="tick-dot"></span>UEMOA</span>
            <span><span class="tick-dot"></span>BCEAO</span>
            <span><span class="tick-dot"></span>DATA VISUALISATION</span>
            <span><span class="tick-dot"></span>ANALYSE SECTORIELLE</span>
            <span><span class="tick-dot"></span>SENEGAL</span>
        </div>
    </div>

    <footer>
        DATA VISION <span>◆</span> PLATEFORME ANALYTIQUE <span>◆</span> SÉNÉGAL & UEMOA
    </footer>

</body>
</html>
"""

if __name__ == "__main__":
    server.run(debug=True)