import duckdb
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd

def load_data():
    con = duckdb.connect("data/transformed/spotify_dw.duckdb", read_only=True)
    # ¡EL CAMBIO MÁGICO! Unimos los hechos con la dimensión para recuperar el artist_name
    query = """
        SELECT f.*, d.artist_name 
        FROM main.fct_popular_tracks f
        LEFT JOIN main.dim_artists d ON f.artist_key = d.artist_key
    """
    df = con.execute(query).df()
    con.close()
    return df

app = dash.Dash(__name__, title="Spotify 2024 Dashboard")

app.layout = html.Div(style={"fontFamily": "sans-serif", "padding": "20px", "backgroundColor": "#121212", "color": "#FFFFFF"}, children=[
    html.H2("🟢 Spotify 2024 Global Trends Dashboard", style={"color": "#1DB954"}),
    
    html.Div([
        html.Label("Filtrar por Artista:", style={"fontWeight": "bold", "color": "#1DB954"}),
        dcc.Dropdown(id="artist-filter", options=[], multi=True, placeholder="Todos los artistas...", style={"color": "#000000"})
    ], style={"width": "50%", "marginBottom": "30px"}),

    html.Div(id="kpis-container", style={"display": "flex", "gap": "20px", "marginBottom": "30px"}),

    html.Div([
        dcc.Graph(id="bar-chart-streams", style={"width": "48%", "display": "inline-block"}),
        dcc.Graph(id="scatter-playlists", style={"width": "48%", "display": "inline-block", "float": "right"}),
    ]),
    
    html.Div([dcc.Graph(id="line-chart-years")], style={"marginTop": "20px"})
])

@app.callback(Output("artist-filter", "options"), Input("artist-filter", "id"))
def populate_dropdown(_):
    df = load_data()
    if "artist_name" in df.columns:
        return [{"label": artist, "value": artist} for artist in sorted(df["artist_name"].dropna().unique())]
    return []

@app.callback(
    Output("kpis-container", "children"), Output("bar-chart-streams", "figure"),
    Output("scatter-playlists", "figure"), Output("line-chart-years", "figure"),
    Input("artist-filter", "value")
)
def update_charts(selected_artists):
    df = load_data()
    art_col = "artist_name"
    
    if selected_artists:
        df = df[df[art_col].isin(selected_artists)]
        
    total_streams = df["streams"].sum()
    avg_score = df["track_score"].mean() if "track_score" in df.columns else 0
    total_tracks = df.shape[0]
    
    card_style = {"background": "#181818", "border": "1px solid #282828", "padding": "15px", "borderRadius": "8px", "flex": "1", "textAlign": "center"}
    kpis = [
        html.Div([html.H3(f"{total_streams:,}", style={"color": "#1DB954"}), html.P("Total Streams")], style=card_style),
        html.Div([html.H3(f"{avg_score:.1f}", style={"color": "#1DB954"}), html.P("Track Score Promedio")], style=card_style),
        html.Div([html.H3(f"{total_tracks}", style={"color": "#1DB954"}), html.P("Canciones en Top")], style=card_style)
    ]
    
    top_art = df.groupby(art_col)["streams"].sum().reset_index().sort_values(by="streams", ascending=False).head(20)
    fig_bar = px.bar(top_art, x="streams", y=art_col, orientation="h", title="Top 20 Artistas por Streams", template="plotly_dark")
    fig_bar.update_traces(marker_color="#1DB954")

    fig_scatter = px.scatter(df, x="playlist_count", y="streams", hover_name="track_name", title="Popularidad en Playlists vs Streams", template="plotly_dark")
    fig_scatter.update_traces(marker_color="#1DB954")

    df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
    df["year"] = df["release_date"].dt.year.fillna(2024).astype(int)
    years_df = df.groupby("year").size().reset_index(name="count")
    fig_line = px.line(years_df, x="year", y="count", title="Evolución Temporal de Lanzamientos", template="plotly_dark", markers=True)
    fig_line.update_traces(line_color="#1DB954")
    
    return kpis, fig_bar, fig_scatter, fig_line

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050)
