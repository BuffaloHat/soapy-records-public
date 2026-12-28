SELECT
  release_id::INTEGER AS release_id,
  type AS image_type,
  uri AS image_uri,
  uri150 AS image_uri_thumbnail,
  width,
  height
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_images.parquet')
