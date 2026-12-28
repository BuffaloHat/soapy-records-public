SELECT
  release_id::INTEGER AS release_id,
  company_id::INTEGER AS company_id,
  name,
  entity_type_name,
  resource_url
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_companies.parquet')
