SELECT
  artist_id::INTEGER AS artist_id,
  url
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/artists_urls.parquet')
