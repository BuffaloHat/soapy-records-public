{{ config(
    materialized = 'view'
) }}

with source as (
    select
        release_id,
        format_name,
        format_quantity,
        format_descriptions
    from {{ ref('stg_releases_formats') }}
),

flattened_descriptions as (
    select
        release_id,
        string_agg(format_descriptions, ', ') as format_descriptions
    from source
    group by release_id
),

final as (
    select
        s.release_id,
        max(s.format_name) as format_name,

        -- Override bad values using CASE
        case
            when s.release_id = 6318079 then 2
            when s.release_id = 11172799 then 2
            when s.release_id = 12520133 then 2
            when s.release_id = 13953234 then 4
            when s.release_id = 18872509 then 2
            when s.release_id = 31003318 then 2
            else cast(max(s.format_quantity) as integer)
        end as format_quantity,

        f.format_descriptions
    from source s
    left join flattened_descriptions f
        on s.release_id = f.release_id
    group by s.release_id, f.format_descriptions
)

select * from final

-- ▒▒▒ LEARNING NOTES ▒▒▒
-- This model makes manual changes to the data
-- It also creates one row per release_id by flattening the format_descriptions