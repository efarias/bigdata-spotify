# IEI095 Big Data — Superstore Sales Pipeline
## Instituto Santo Tomás, Sede Arica · 2026-1

Pipeline end-to-end con Modern Data Stack.

| Capa | Herramienta |
|---|---|
| Ingesta | Polars |
| Transformación | dbt Core + DuckDB |
| Orquestación | Prefect |
| Visualización | Plotly + Dash |

## Comandos

```bash
make build      # Construir el entorno (primera vez)
make verify     # Verificar que todo está instalado
make ingest     # Ejecutar ingesta
make pipeline   # Pipeline completo
make dashboard  # Levantar dashboard en localhost:8050
```

## Integrante(s)

- Nombre: Mauricio Aliaga, Fabian Moore, Lukas Rozas
- Sección:
## Modelo Multidimensional
El proyecto organiza los datos bajo un esquema estrella, siguiendo los principios de modelado dimensional de Kimball.

* **Tabla de Hechos (`fct_popular_tracks`)**: Representa el evento de negocio "reproducción de canciones". Contiene las medidas clave: `streams`, `track_score` y `playlist_count`[cite: 2].
* **Dimensión (`dim_artists`)**: Contiene atributos descriptivos como `artist_name`, aportando contexto interpretativo al modelo[cite: 2].
* **Relación**: Ambas tablas se vinculan mediante la clave foránea `artist_key`, lo que permite agregar las medidas por distintos atributos del artista sin duplicar información[cite: 2].
EOF
