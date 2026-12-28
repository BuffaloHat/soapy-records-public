SELECT
  release_id::BIGINT AS release_id,
  track_position,
  track_title,
  track_duration
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_tracklist.parquet')
