{{ config(materialized='view') }}

-- Source: personal Excel → Parquet pipeline (scripts/excel_to_parquet.py)
-- NOTE: We cast types explicitly in staging to lock correctness.

WITH src AS (
  SELECT
    -- Strings (trimmed)
    artist::TEXT                AS artist,
    title::TEXT                 AS title,
    "Original Reissue"::TEXT    AS original_reissue,

    -- Floats (no rounding)
    CAST(price       AS DOUBLE) AS price,
    CAST("Price OTD" AS DOUBLE) AS price_otd,
    CAST("Price Record" AS DOUBLE) AS price_per_record,

    -- Integers
    CAST(records    AS INTEGER) AS records,
    CAST(release_id AS INTEGER) AS release_id
  FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/personal_raw/vinyl_collection.parquet')
)

SELECT
  TRIM(artist)             AS artist,
  TRIM(title)              AS title,
  TRIM(original_reissue)   AS original_reissue,
  price,
  price_otd,
  price_per_record,
  records,
  release_id
FROM src
