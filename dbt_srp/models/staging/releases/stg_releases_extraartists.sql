SELECT
  release_id::INT AS release_id,
  track_title,
  track_position,
  name AS artist_name,
  role,
  artist_id::INT AS artist_id
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_extraartists.parquet')
