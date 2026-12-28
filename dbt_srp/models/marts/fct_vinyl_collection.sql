{{ config(materialized='table') }}

-- Fact table for personal vinyl collection
-- Source: stg_vinyl_collection

SELECT
    release_id,
    artist,
    title,
    records,
    original_reissue,
    price,
    price_otd,
    price_per_record
FROM {{ ref('stg_vinyl_collection') }}
