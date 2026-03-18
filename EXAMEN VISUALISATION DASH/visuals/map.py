import plotly.express as px

def create_bank_map(df):

    fig = px.scatter_mapbox(
        df,
        lat="latitude",
        lon="longitude",
        hover_name="bank",
        size="total_assets",
        color="bank",
        zoom=6,
        height=600
    )

    fig.update_layout(
        mapbox_style="carto-positron"
    )

    return fig