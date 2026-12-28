SELECT
  label_id::INTEGER AS label_id,
  image_type,
  image_uri,
  width,
  height
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/labels_images.parquet')
