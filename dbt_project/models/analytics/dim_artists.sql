{{ config(materialized='table') }}

select
    row_number() over (order by artist_name) as artist_key,
    artist_name,
    count(distinct track_name) as total_tracks
from {{ ref('stg_spotify') }}
group by artist_name
