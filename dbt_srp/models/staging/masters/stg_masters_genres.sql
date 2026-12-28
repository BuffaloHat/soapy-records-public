SELECT
  master_id::INTEGER AS master_id,
  genre
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_genres.parquet')
