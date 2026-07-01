import subprocess
from prefect import flow, task
from flows.ingest_spotify import ingest_spotify_data

@task(name="run-dbt-models")
def run_dbt_transformations():
    # 1. Forzar la instalación de dependencias internas de dbt
    subprocess.run(["dbt", "deps"], cwd="dbt_project")
    
    # 2. Ejecutar las transformaciones analíticas
    result = subprocess.run(
        ["dbt", "run", "--profiles-dir", "."],
        cwd="dbt_project",
        capture_output=True, text=True
    )
    
    # Si hay un error, imprimimos el stdout para ver el detalle real en el log de Docker
    if result.returncode != 0:
        print(f"❌ DETALLE DEL ERROR EN DBT:\n{result.stdout}\n{result.stderr}")
        raise Exception(f"Error en dbt Core. Revisa los logs de arriba.")
    print("✅ Transformación dbt Core ejecutada con éxito.")

@flow(name="Spotify Analytics Pipeline", log_prints=True)
def run_spotify_pipeline():
    # 1. Ingesta estructurada Polars -> DuckDB Raw
    ingest_spotify_data()
    
    # 2. Modelamiento dimensional (Esquema Estrella) dbt
    run_dbt_transformations()
    print("🚀 Pipeline completado con éxito. Modelos cargados en el Data Warehouse.")

if __name__ == "__main__":
    run_spotify_pipeline()
