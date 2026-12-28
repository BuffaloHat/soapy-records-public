SELECT
  master_id::BIGINT AS master_id,
  artist_id::BIGINT AS artist_id,
  name AS artist_name,
  anv,
  role,
  "join" AS join_phrase,
  tracks,
  resource_url
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_artists.parquet')
