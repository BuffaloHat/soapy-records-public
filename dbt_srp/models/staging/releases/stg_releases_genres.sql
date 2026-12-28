SELECT
  release_id::INTEGER AS release_id,
  genre
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_genres.parquet')
