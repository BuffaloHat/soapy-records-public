SELECT
  master_id::INTEGER AS master_id,
  type AS image_type,
  uri AS image_uri,
  resource_url,
  uri150,
  width::INTEGER AS width,
  height::INTEGER AS height
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_images.parquet')
