{{ config(materialized='table') }}

-- fct_music_inventory (DuckDB target)
-- NOTE: explicit casts make types deterministic for Postgres export.

with src as (
  select * from {{ ref('int_releases_inventory') }}
)

select
  -- Keys: use BIGINT
  cast(release_id as BIGINT) as release_id,
  cast(artist_id as BIGINT) as artist_id,
  cast(master_id as BIGINT) as master_id,
  cast(label_id as BIGINT) as label_id,

  -- Text attributes
  cast(album_name as VARCHAR) as album_name,
  cast(artist as VARCHAR) as artist,
  cast(catalog_number as VARCHAR) as catalog_number,
  cast(pressing_country as VARCHAR) as pressing_country,
  cast(media_type as VARCHAR) as media_type,
  cast(media_desc as VARCHAR) as media_desc,
  cast(genre as VARCHAR) as genre,

  -- Dates / Year
  cast(release_year as SMALLINT) as release_year,
  try_cast(release_date as DATE) as release_date,

  -- Integers
  cast(disc_count as INTEGER) as disc_count,
  cast(track_count as INTEGER) as track_count,

  -- URLs (Metabase: set field type to URL in Data Model)
  cast(cover_image_uri as VARCHAR) as cover_image_uri

from src
