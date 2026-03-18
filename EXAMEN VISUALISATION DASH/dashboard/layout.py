from dash import dcc, html
import dash_bootstrap_components as dbc

BACKGROUND = "#2b2d42"
SIDEBAR = "#2f3245"
CARD = "#3a3f5c"
TEXT = "#e6e8ef"


def create_layout(df):

    sidebar = html.Div(

        [

            html.H2("📊 Banking Dashboard", style={"color": TEXT}),
            html.Hr(),

            dbc.Nav(
                [
                    dbc.NavLink("📊 Dashboard", active=True),
                ],
                vertical=True,
                pills=True,
            ),

        ],

        style={
            "position": "fixed",
            "top": 0,
            "left": 0,
            "bottom": 0,
            "width": "220px",
            "padding": "20px",
            "backgroundColor": SIDEBAR,
        },

    )

    card_style = {
        "backgroundColor": CARD,
        "borderRadius": "12px",
        "padding": "20px",
        "color": TEXT,
    }

    content = html.Div(

        [

            html.H3("Banking Sector Analysis", style={"color": TEXT}),

            html.Br(),

            dbc.Row([

                dbc.Col([
                    html.Label("Bank"),
                    dcc.Dropdown(
                        id="bank_filter",
                        options=[{"label": b, "value": b}
                                 for b in sorted(df["Sigle"].unique())],
                        multi=True
                    )
                ]),

                dbc.Col([
                    html.Label("Year"),
                    dcc.Dropdown(
                        id="year_filter",
                        options=[{"label": int(y), "value": int(y)}
                                 for y in sorted(df["ANNEE"].unique())],
                        multi=True
                    )
                ])

            ]),

            html.Br(),

            dbc.Row([

                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H6("Banks"),
                    html.H3(id="kpi-banques")
                ]), style=card_style)),

                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H6("Agencies"),
                    html.H3(id="kpi-agences")
                ]), style=card_style)),

                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H6("Accounts"),
                    html.H3(id="kpi-comptes")
                ]), style=card_style)),

                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H6("Net Profit"),
                    html.H3(id="kpi-resultat")
                ]), style=card_style))

            ]),

            html.Br(),

            dbc.Row([

                dbc.Col(dcc.Graph(id="resultat-bank-chart"), width=6),
                dbc.Col(dcc.Graph(id="ranking-chart"), width=6)

            ]),

            html.Br(),

            dbc.Row([

                dbc.Col(dcc.Graph(id="resultat-annee-chart"), width=6),
                dbc.Col(dcc.Graph(id="map-chart"), width=6)

            ]),

            html.Br(),

            dcc.Graph(id="radar-chart"),

        ],

        style={
            "marginLeft": "240px",
            "padding": "20px",
            "backgroundColor": BACKGROUND,
            "minHeight": "100vh",
            "color": TEXT
        }

    )

    return html.Div([sidebar, content])