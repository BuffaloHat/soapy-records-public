{{ config(materialized = "table") }}

select
    cast(release_id as BIGINT) as release_id,
    cast(image_uri as VARCHAR) as image_uri,
    cast(image_uri_thumbnail as VARCHAR) as image_uri_thumbnail,
    cast(image_type as VARCHAR) as image_type,
    cast(width as integer) as width,
    cast(height as integer) as height
from {{ ref('stg_releases_images') }}
