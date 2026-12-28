SELECT
  artist_id::INTEGER AS artist_id,
  alias_id::INTEGER AS alias_id,
  alias_name
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/artists_aliases.parquet')
