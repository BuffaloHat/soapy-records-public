{{ config(materialized='table') }}

WITH images AS (
    SELECT
        artist_id,
        uri AS artist_image_uri
    FROM {{ ref('stg_artists_images') }}
    QUALIFY ROW_NUMBER() OVER (PARTITION BY artist_id ORDER BY artist_id) = 1
)

SELECT
    cast(a.artist_id as BIGINT) as artist_id,
    cast(a.artist_name as VARCHAR) as artist_name,
    cast(a.real_name as VARCHAR) as real_name,
    cast(a.profile as VARCHAR) as profile,
    cast(i.artist_image_uri as VARCHAR) as artist_image_uri
FROM {{ ref('stg_artists_main') }} a
LEFT JOIN images i
    ON a.artist_id = i.artist_id

