SELECT
  master_id::BIGINT AS master_id,
  uri AS video_uri,
  title AS video_title,
  description AS video_description,
  duration::BIGINT AS video_duration,
  embed::BOOLEAN AS embed_flag
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_videos.parquet')
