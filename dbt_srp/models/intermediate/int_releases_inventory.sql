-- models/intermediate/int_releases_inventory.sql

{{ config(
    materialized = 'view'
) }}

WITH base AS (
    SELECT
        r.release_id,
        r.master_id,
        r.title AS album_name,
        r.country AS pressing_country,
        r.released AS release_date,
        CAST(SUBSTR(r.released, 1, 4) AS INTEGER) AS release_year
    FROM {{ ref('stg_releases_main') }} r
),

artists AS (
    SELECT
        release_id,
        artist_name AS artist,
        artist_id
    FROM {{ ref('stg_releases_artists') }}
    QUALIFY ROW_NUMBER() OVER (PARTITION BY release_id ORDER BY release_id) = 1
),

labels AS (
    SELECT
        release_id,
        label_id,
        catalog_number
    FROM {{ ref('stg_releases_labels') }}
    QUALIFY ROW_NUMBER() OVER (PARTITION BY release_id ORDER BY release_id) = 1
),

formats AS (
    SELECT
        release_id,
        format_name AS media_type,
        format_descriptions AS media_desc,
        CAST(NULLIF(SUBSTR(CAST(format_quantity AS VARCHAR), 1, 1), 'x') AS INTEGER) AS disc_count
    FROM {{ ref('int_releases_formats_clean') }}
    QUALIFY ROW_NUMBER() OVER (PARTITION BY release_id ORDER BY release_id) = 1
),

genres AS (
    SELECT
        release_id,
        genre
    FROM {{ ref('stg_releases_genres') }}
    QUALIFY ROW_NUMBER() OVER (PARTITION BY release_id ORDER BY release_id) = 1
),

track_counts AS (
    SELECT
        release_id,
        COUNT(*) AS track_count
    FROM {{ ref('stg_releases_tracklist') }}
    GROUP BY release_id
),

images AS (
    SELECT
        release_id,
        image_uri AS cover_image_uri
    FROM {{ ref('stg_releases_images') }}
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY release_id
        ORDER BY CASE WHEN image_type = 'primary' THEN 0 ELSE 1 END
    ) = 1
)

SELECT
    b.release_id,
    b.master_id,
    b.album_name,
    a.artist_id,
    a.artist,
    l.label_id,
    l.catalog_number,
    b.pressing_country,
    b.release_date,
    b.release_year,
    f.media_type,
    f.media_desc,
    f.disc_count,
    g.genre,
    t.track_count,
    i.cover_image_uri
FROM base b
LEFT JOIN artists a ON b.release_id = a.release_id
LEFT JOIN labels l ON b.release_id = l.release_id
LEFT JOIN formats f ON b.release_id = f.release_id
LEFT JOIN genres g ON b.release_id = g.release_id
LEFT JOIN track_counts t ON b.release_id = t.release_id
LEFT JOIN images i ON b.release_id = i.release_id

-- ▒▒▒ LEARNING NOTES ▒▒▒
-- This model creates one row per Discogs release_id.
-- It flattens multiple staging sources into a usable inventory base.
-- Only the first-listed artist, label, genre, and image are kept (no real priority yet).
-- QUALIFY uses ORDER BY release_id as a deterministic fallback to avoid errors.
-- Joins are all LEFT JOINs to retain all releases, even with missing attributes.
-- `formats` now uses actual column names: format_name and format_quantity.
-- `images` now filters by image_type and selects image_uri (not thumbnail).
