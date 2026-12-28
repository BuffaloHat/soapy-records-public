import os
import json
import pandas as pd
from tqdm import tqdm

# Define paths
json_dir = "/Users/mattkennedy/Projects/srp/data_raw/releases"
output_dir = "/Users/mattkennedy/Projects/srp/data_raw/discogs_raw"
os.makedirs(output_dir, exist_ok=True)

# Initialize lists for all tables
main_rows = []
artists_rows = []
labels_rows = []
formats_rows = []
identifiers_rows = []
companies_rows = []
genres_rows = []
styles_rows = []
notes_rows = []
community_rows = []
extraartists_rows = []
tracklist_rows = []
images_rows = []

# Loop through release JSON files
for file in tqdm(os.listdir(json_dir)):
    if not file.endswith(".json"):
        continue

    with open(os.path.join(json_dir, file), "r", encoding="utf-8") as f:
        data = json.load(f)

    release_id = data.get("id")

    # Main table
    main_rows.append({
        "release_id": release_id,
        "title": data.get("title"),
        "status": data.get("status"),
        "year": data.get("year"),
        "released": data.get("released"),
        "country": data.get("country"),
        "master_id": data.get("master_id"),
        "notes": data.get("notes"),
        "data_quality": data.get("data_quality")
    })

    # Artists
    for artist in data.get("artists", []):
        artists_rows.append({
            "release_id": release_id,
            "artist_id": artist.get("id"),
            "name": artist.get("name"),
            "anv": artist.get("anv"),
            "role": artist.get("role"),
            "join": artist.get("join")
        })

    # Labels
    for label in data.get("labels", []):
        labels_rows.append({
            "release_id": release_id,
            "label_id": label.get("id"),
            "name": label.get("name"),
            "catno": label.get("catno")
        })

    # Formats
    for fmt in data.get("formats", []):
        formats_rows.append({
            "release_id": release_id,
            "name": fmt.get("name"),
            "qty": fmt.get("qty"),
            "descriptions": ", ".join(fmt.get("descriptions", [])) if fmt.get("descriptions") else None
        })

    # Identifiers
    for ident in data.get("identifiers", []):
        identifiers_rows.append({
            "release_id": release_id,
            "type": ident.get("type"),
            "value": ident.get("value"),
            "description": ident.get("description")
        })

    # Companies
    for comp in data.get("companies", []):
        companies_rows.append({
            "release_id": release_id,
            "company_id": comp.get("id"),
            "name": comp.get("name"),
            "entity_type_name": comp.get("entity_type_name"),
            "resource_url": comp.get("resource_url")
        })

    # Genres
    for genre in data.get("genres", []):
        genres_rows.append({
            "release_id": release_id,
            "genre": genre
        })

    # Styles
    for style in data.get("styles", []):
        styles_rows.append({
            "release_id": release_id,
            "style": style
        })

    # Notes (if separate from main notes)
    if data.get("notes"):
        notes_rows.append({
            "release_id": release_id,
            "notes": data.get("notes")
        })

    # Community
    if data.get("community"):
        comm = data["community"]
        community_rows.append({
            "release_id": release_id,
            "have": comm.get("have"),
            "want": comm.get("want"),
            "rating_count": comm.get("rating", {}).get("count"),
            "rating_average": comm.get("rating", {}).get("average")
        })

    # Tracklist rows (base track data)
    for track in data.get("tracklist", []):
        tracklist_rows.append({
            "release_id": release_id,
            "track_position": track.get("position"),
            "track_title": track.get("title"),
            "track_duration": track.get("duration")
        })

    # Extraartists (already handled)
    for extra in track.get("extraartists", []):
        extraartists_rows.append({
            "release_id": release_id,
            "track_title": track.get("title"),
            "track_position": track.get("position"),
            "name": extra.get("name"),
            "role": extra.get("role"),
            "artist_id": extra.get("id")
        })

    # Images
    for img in data.get("images", []):
        images_rows.append({
            "release_id": release_id,
            "type": img.get("type"),
            "uri": img.get("uri"),
            "uri150": img.get("uri150"),
            "width": img.get("width"),
            "height": img.get("height")
        })

# Save all dataframes to Parquet
pd.DataFrame(main_rows).to_parquet(f"{output_dir}/releases_main.parquet", index=False)
pd.DataFrame(artists_rows).to_parquet(f"{output_dir}/releases_artists.parquet", index=False)
pd.DataFrame(labels_rows).to_parquet(f"{output_dir}/releases_labels.parquet", index=False)
pd.DataFrame(formats_rows).to_parquet(f"{output_dir}/releases_formats.parquet", index=False)
pd.DataFrame(identifiers_rows).to_parquet(f"{output_dir}/releases_identifiers.parquet", index=False)
pd.DataFrame(companies_rows).to_parquet(f"{output_dir}/releases_companies.parquet", index=False)
pd.DataFrame(genres_rows).to_parquet(f"{output_dir}/releases_genres.parquet", index=False)
pd.DataFrame(styles_rows).to_parquet(f"{output_dir}/releases_styles.parquet", index=False)
pd.DataFrame(notes_rows).to_parquet(f"{output_dir}/releases_notes.parquet", index=False)
pd.DataFrame(community_rows).to_parquet(f"{output_dir}/releases_community.parquet", index=False)
pd.DataFrame(tracklist_rows).to_parquet(f"{output_dir}/releases_tracklist.parquet", index=False)
pd.DataFrame(extraartists_rows).to_parquet(f"{output_dir}/releases_extraartists.parquet", index=False)
pd.DataFrame(images_rows).to_parquet(f"{output_dir}/releases_images.parquet", index=False)

print("✅ Release flattening complete.")


