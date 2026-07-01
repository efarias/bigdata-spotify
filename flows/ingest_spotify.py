import polars as pl
import duckdb
from prefect import task
import os

@task(name="ingest-spotify", retries=2, retry_delay_seconds=15)
def ingest_spotify_data():
    csv_path = "data/raw/spotify_2024.csv"
    db_path = "data/transformed/spotify_dw.duckdb"
    
    print(f"📖 Leyendo origen de datos: {csv_path}")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # Lectura eficiente con Polars
    df = pl.read_csv(csv_path, ignore_errors=True)
    
    # Limpieza inicial de nombres de columnas (minúsculas y sin espacios)
    clean_cols = [col.strip().lower().replace(" ", "_") for col in df.columns]
    df.columns = clean_cols
    
    # Limpieza estricta de la columna clave de reproducciones
    if "spotify_streams" in df.columns:
        df = df.with_columns(
            pl.col("spotify_streams")
            .cast(pl.String)
            .str.replace_all(r"[^\d]", "")  # Remueve caracteres no numéricos
            .cast(pl.Int64, strict=False)
            .fill_null(0)
        )
    
    print(f"✅ Ingesta Polars finalizada: {df.shape[0]} filas procesadas.")
    
    # Carga limpia en la base de datos local (Capa RAW)
    con = duckdb.connect(db_path)
    con.execute("CREATE SCHEMA IF NOT EXISTS raw;")
    con.execute("CREATE OR REPLACE TABLE raw.raw_spotify AS SELECT * FROM df;")
    con.close()
    print(f"⚡ Capa inmutable creada en DuckDB (raw.raw_spotify).")

if __name__ == "__main__":
    ingest_spotify_data()
