{{ config(
    materialized = 'table',
    description = "Dimension table of genre and style combinations per release_id. Used for descriptive labeling."
) }}

WITH genres AS (
    SELECT
        release_id,
        genre
    FROM {{ ref('stg_releases_genres') }}
),

styles AS (
    SELECT
        release_id,
        style
    FROM {{ ref('stg_releases_styles') }}
),

genre_agg AS (
    SELECT
        release_id,
        STRING_AGG(DISTINCT genre, ', ' ORDER BY genre) AS genre
    FROM genres
    GROUP BY release_id
),

style_agg AS (
    SELECT
        release_id,
        STRING_AGG(DISTINCT style, ', ' ORDER BY style) AS style
    FROM styles
    GROUP BY release_id
),

merged AS (
    SELECT
        COALESCE(g.release_id, s.release_id) AS release_id,
        g.genre,
        s.style
    FROM genre_agg g
    FULL OUTER JOIN style_agg s
      ON g.release_id = s.release_id
),

final AS (
    SELECT
        release_id,
        genre,
        style,
        TRIM(BOTH ', ' FROM CONCAT_WS(', ', genre, style)) AS genre_style
    FROM merged
)

SELECT
    cast(release_id as BIGINT) as release_id,
    cast(genre as VARCHAR) as genre,
    cast(style as VARCHAR) as style,
    cast(genre_style as VARCHAR) as genre_style
FROM final
