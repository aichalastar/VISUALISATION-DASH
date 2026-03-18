import plotly.express as px

def compare_banks(df):

    fig = px.bar(
        df,
        x="bank",
        y="total_assets",
        color="bank",
        title="Comparaison des actifs par banque"
    )

    return fig