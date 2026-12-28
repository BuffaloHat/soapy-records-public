SELECT
  artist_id::INTEGER AS artist_id,
  type,
  width::INTEGER AS width,
  height::INTEGER AS height,
  uri,
  uri150,
  resource_url
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/artists_images.parquet')
