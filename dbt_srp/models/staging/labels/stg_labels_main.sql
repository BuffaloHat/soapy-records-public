SELECT
  label_id::INTEGER AS label_id,
  name AS label_name,
  profile,
  contact_info,
  data_quality,
  uri,
  resource_url
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/labels_main.parquet')
