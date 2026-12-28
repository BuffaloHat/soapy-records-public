SELECT
  master_id::BIGINT AS master_id,
  style AS style
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_styles.parquet')
