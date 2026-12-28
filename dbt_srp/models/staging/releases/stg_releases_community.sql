SELECT
  release_id::INTEGER AS release_id,
  have::INTEGER AS have,
  want::INTEGER AS want,
  rating_count::INTEGER AS rating_count,
  rating_average::DOUBLE AS community_rating
FROM read_parquet('/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/releases_community.parquet')
