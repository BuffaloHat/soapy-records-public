SELECT
  release_id::INTEGER AS release_id,
  type AS identifier_type,
  value AS identifier_value,
  description
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_identifiers.parquet')
