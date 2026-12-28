{{ config(materialized='table') }}

SELECT
    cast(label_id as BIGINT) as label_id,
    cast(label_name as VARCHAR) as label_name,
    cast(profile as VARCHAR) as label_profile,
    cast(contact_info as VARCHAR) as contact_info
FROM {{ ref('stg_labels_main') }}
