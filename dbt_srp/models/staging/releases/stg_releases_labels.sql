SELECT
  release_id::INT AS release_id,
  label_id::INT AS label_id,
  name AS label_name,
  catno AS catalog_number
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_labels.parquet')
