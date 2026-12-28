import os
import json
import pandas as pd
from tqdm import tqdm

# Define input/output directories
input_dir = "/Users/mattkennedy/Projects/srp/data_raw/masters"
output_dir = "/Users/mattkennedy/Projects/srp/data_raw/discogs_raw"

# Prepare containers for each table
masters_main = []
masters_artists = []
masters_genres = []
masters_styles = []
masters_tracklist = []
masters_extraartists = []
masters_videos = []
masters_images = []

# Loop through all master JSON files
for filename in tqdm(os.listdir(input_dir)):
    if filename.endswith(".json"):
        with open(os.path.join(input_dir, filename), "r") as f:
            data = json.load(f)
        
        master_id = data.get("id")

        # Main table
        masters_main.append({
            "master_id": master_id,
            "title": data.get("title"),
            "year": data.get("year"),
            "main_release": data.get("main_release"),
            "most_recent_release": data.get("most_recent_release"),
            "num_for_sale": data.get("num_for_sale"),
            "lowest_price": data.get("lowest_price"),
            "data_quality": data.get("data_quality"),
        })

        # Artists table
        for artist in data.get("artists", []):
            masters_artists.append({
                "master_id": master_id,
                "artist_id": artist.get("id"),
                "name": artist.get("name"),
                "anv": artist.get("anv"),
                "role": artist.get("role"),
                "join": artist.get("join"),
                "tracks": artist.get("tracks"),
                "resource_url": artist.get("resource_url"),
            })

        # Genres
        for genre in data.get("genres", []):
            masters_genres.append({
                "master_id": master_id,
                "genre": genre
            })

        # Styles
        for style in data.get("styles", []):
            masters_styles.append({
                "master_id": master_id,
                "style": style
            })

        # Tracklist and Extraartists
        for track in data.get("tracklist", []):
            track_id = f"{master_id}_{track.get('position')}"
            masters_tracklist.append({
                "master_id": master_id,
                "track_id": track_id,
                "position": track.get("position"),
                "title": track.get("title"),
                "duration": track.get("duration"),
                "type": track.get("type_")
            })
            for ea in track.get("extraartists", []):
                masters_extraartists.append({
                    "track_id": track_id,
                    "master_id": master_id,
                    "artist_id": ea.get("id"),
                    "name": ea.get("name"),
                    "role": ea.get("role"),
                    "anv": ea.get("anv"),
                    "join": ea.get("join"),
                    "tracks": ea.get("tracks"),
                    "resource_url": ea.get("resource_url")
                })

        # Videos
        for video in data.get("videos", []):
            masters_videos.append({
                "master_id": master_id,
                "uri": video.get("uri"),
                "title": video.get("title"),
                "description": video.get("description"),
                "duration": video.get("duration"),
                "embed": video.get("embed")
            })

        # Images
        for image in data.get("images", []):
            masters_images.append({
                "master_id": master_id,
                "type": image.get("type"),
                "uri": image.get("uri"),
                "resource_url": image.get("resource_url"),
                "uri150": image.get("uri150"),
                "width": image.get("width"),
                "height": image.get("height")
            })

# Save all outputs
pd.DataFrame(masters_main).to_parquet(os.path.join(output_dir, "masters_main.parquet"))
pd.DataFrame(masters_artists).to_parquet(os.path.join(output_dir, "masters_artists.parquet"))
pd.DataFrame(masters_genres).to_parquet(os.path.join(output_dir, "masters_genres.parquet"))
pd.DataFrame(masters_styles).to_parquet(os.path.join(output_dir, "masters_styles.parquet"))
pd.DataFrame(masters_tracklist).to_parquet(os.path.join(output_dir, "masters_tracklist.parquet"))
pd.DataFrame(masters_extraartists).to_parquet(os.path.join(output_dir, "masters_extraartists.parquet"))
pd.DataFrame(masters_videos).to_parquet(os.path.join(output_dir, "masters_videos.parquet"))
pd.DataFrame(masters_images).to_parquet(os.path.join(output_dir, "masters_images.parquet"))

print("✅ Master flattening complete.")

