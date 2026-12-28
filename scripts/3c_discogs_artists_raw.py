import os
import json
import pandas as pd
from tqdm import tqdm

# 📁 Input directory
input_dir = "/Users/mattkennedy/Projects/srp/data_raw/artists"

# 📁 Output directory
output_dir = "/Users/mattkennedy/Projects/srp/data_raw/discogs_raw"
os.makedirs(output_dir, exist_ok=True)

# 🧰 Storage for each output table
artist_main = []
artist_aliases = []
artist_members = []
artist_urls = []
artist_images = []  # Included now that sample size is full

# 🧹 Loop through all artist JSON files
for filename in tqdm(os.listdir(input_dir)):
    if filename.endswith(".json"):
        path = os.path.join(input_dir, filename)
        with open(path, "r") as f:
            data = json.load(f)

        artist_id = data.get("id")

        # artist_main
        artist_main.append({
            "artist_id": artist_id,
            "name": data.get("name"),
            "real_name": data.get("realname"),
            "profile": data.get("profile"),
            "data_quality": data.get("data_quality")
        })

        # artist_aliases
        for alias in data.get("aliases", []):
            artist_aliases.append({
                "artist_id": artist_id,
                "alias_id": alias.get("id"),
                "alias_name": alias.get("name")
            })

        # artist_members
        for member in data.get("members", []):
            artist_members.append({
                "artist_id": artist_id,
                "member_id": member.get("id"),
                "member_name": member.get("name"),
                "active": member.get("active")
            })

        # artist_urls
        for url in data.get("urls", []):
            artist_urls.append({
                "artist_id": artist_id,
                "url": url
            })

        # artist_images
        for image in data.get("images", []):
            artist_images.append({
                "artist_id": artist_id,
                "type": image.get("type"),
                "width": image.get("width"),
                "height": image.get("height"),
                "uri": image.get("uri"),
                "uri150": image.get("uri150"),
                "resource_url": image.get("resource_url")
            })

# 💾 Export to Parquet
pd.DataFrame(artist_main).to_parquet(f"{output_dir}/artists_main.parquet", index=False)
pd.DataFrame(artist_aliases).to_parquet(f"{output_dir}/artists_aliases.parquet", index=False)
pd.DataFrame(artist_members).to_parquet(f"{output_dir}/artists_members.parquet", index=False)
pd.DataFrame(artist_urls).to_parquet(f"{output_dir}/artists_urls.parquet", index=False)
pd.DataFrame(artist_images).to_parquet(f"{output_dir}/artists_images.parquet", index=False)

print("✅ Artist flattening complete.")

