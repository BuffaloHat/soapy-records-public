{{ config(materialized = "table") }}


select
    cast(release_id as BIGINT) as release_id,
    cast(rating_count as integer) as rating_count,
    cast(community_rating as float) as rating_average,
    cast(have as integer) as community_have,
    cast(want as integer) as community_want

from {{ ref('stg_releases_community') }}

