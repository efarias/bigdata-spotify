{{ config(materialized='table') }}

select
    row_number() over (order by s.track_name) as track_key,
    a.artist_key,
    s.track_name,
    s.streams,
    s.track_score,
    s.playlist_count,
    s.release_date
from {{ ref('stg_spotify') }} s
left join {{ ref('dim_artists') }} a on s.artist_name = a.artist_name
