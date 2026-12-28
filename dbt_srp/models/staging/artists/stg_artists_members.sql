SELECT
  artist_id::INTEGER AS artist_id,
  member_id::INTEGER AS member_id,
  member_name,
  active
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/artists_members.parquet')
