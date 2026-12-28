{{ config(materialized='table') }}

SELECT
    cast(master_id  as BIGINT) as master_id,
    cast(title as VARCHAR) as album_name_master,
    cast(year as SMALLINT) as master_year
FROM {{ ref('stg_masters_main') }}

