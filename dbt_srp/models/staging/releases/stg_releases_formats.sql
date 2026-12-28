SELECT
  release_id::INT AS release_id,
  "name" AS format_name,
  qty AS format_quantity,
  descriptions AS format_descriptions
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_formats.parquet')
