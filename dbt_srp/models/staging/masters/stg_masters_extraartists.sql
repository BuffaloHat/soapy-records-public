SELECT
  track_id,
  master_id::BIGINT AS master_id,
  artist_id::BIGINT AS artist_id,
  name AS artist_name,
  role,
  anv,
  "join" AS join_phrase,
  tracks,
  resource_url
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_extraartists.parquet')
