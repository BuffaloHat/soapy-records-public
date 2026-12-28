SELECT
  release_id::INTEGER AS release_id,
  title,
  status,
  year::INTEGER AS year,
  released,
  country,
  master_id::INTEGER AS master_id,
  notes,
  data_quality
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_main.parquet')
