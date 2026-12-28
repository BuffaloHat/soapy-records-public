-- models/staging/stg_artists_main.sql
SELECT
  artist_id::INTEGER AS artist_id,
  name AS artist_name,
  real_name,
  profile,
  data_quality
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/artists_main.parquet')

-- no semicolon!
