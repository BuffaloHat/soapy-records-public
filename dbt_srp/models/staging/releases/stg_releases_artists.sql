SELECT
  release_id::INTEGER AS release_id,
  artist_id::INTEGER AS artist_id,
  name AS artist_name,
  anv,
  role,
  "join" AS join_phrase
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_artists.parquet')
