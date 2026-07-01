{{ config(materialized='view') }}

select
    cast(track as varchar) as track_name,
    cast(artist as varchar) as artist_name,
    cast(spotify_streams as bigint) as streams,
    cast(track_score as double) as track_score,
    cast(replace(cast(spotify_playlist_count as varchar), ',', '') as integer) as playlist_count,
    cast(release_date as varchar) as release_date
from {{ source('raw', 'raw_spotify') }}
where spotify_streams is not null and spotify_streams >= 0
