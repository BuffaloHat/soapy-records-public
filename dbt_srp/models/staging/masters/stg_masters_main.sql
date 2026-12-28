SELECT
  master_id::BIGINT AS master_id,
  title,
  year::BIGINT AS year,
  main_release::BIGINT AS main_release_id,
  most_recent_release::BIGINT AS most_recent_release_id,
  num_for_sale::BIGINT AS num_for_sale,
  lowest_price::DOUBLE AS lowest_price,
  data_quality
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/masters_main.parquet')
