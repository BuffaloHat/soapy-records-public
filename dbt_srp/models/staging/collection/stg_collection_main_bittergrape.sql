-- models/staging/collection/stg_collection_main_bittergrape.sql

{{ config(materialized = "view") }}

SELECT
    CAST(release_id AS INTEGER) AS release_id,  -- primary key
    CAST(instance_id AS BIGINT) AS instance_id,
    CAST(folder_id AS INTEGER) AS folder_id,
    CAST(rating AS INTEGER) AS rating,
    date_added,
    CAST(master_id AS INTEGER) AS master_id,
    title,
    year,
    label,
    format,
    country,
    catalog_number,
    genre,
    style,
    condition
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/collection_main_bittergrape.parquet')

-- Notes:
-- • Source: Flattened Discogs API user collection file (bittergrape)
-- • release_id = primary key for this staging model
-- • condition was extracted from the notes array during flattening
-- • genre/style are comma-separated arrays; may be normalized later
