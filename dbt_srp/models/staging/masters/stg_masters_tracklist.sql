SELECT
  master_id::BIGINT AS master_id,
  track_id AS track_id,
  position AS track_position,
  title AS track_title,
  duration AS track_duration,
  type AS track_type
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_tracklist.parquet')
