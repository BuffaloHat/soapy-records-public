-- models/marts/fct_collection_bittergrape.sql

{{ config(materialized = "table") }}

SELECT
    CAST(release_id as BIGINT) as release_id,          -- FK to dim_release or fct_music_inventory
    CAST(instance_id AS BIGINT) AS instance_id,        -- Unique per collection item
    CAST(master_id AS BIGINT) AS master_id,            -- Optional
    CAST(title as VARCHAR) as album_name,              -- Renamed for clarity
    try_cast(left(date_added, 10) as DATE) as date_added,
    CAST(year as SMALLINT) as release_year,
    CAST(format as VARCHAR) as format,    
    CAST(catalog_number as VARCHAR) as catalog_number,    
    CAST(folder_id as INTEGER) as folder_id,            -- Typically 0 = "All"
    CAST(rating as INTEGER) as rating,                  -- 0–5 star user rating
    CAST(condition as VARCHAR) as condition             -- From notes.value array
FROM {{ ref('stg_collection_main_bittergrape') }}
