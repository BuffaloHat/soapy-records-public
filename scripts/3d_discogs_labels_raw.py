import os
import json
import pandas as pd
from tqdm import tqdm

# Set paths
json_folder = "/Users/mattkennedy/Projects/srp/data_raw/labels/"
output_folder = "/Users/mattkennedy/Projects/srp/data_raw/discogs_raw/"

# Create output folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Initialize lists
labels_main = []
labels_images = []

# Loop through all label JSON files
for filename in tqdm(os.listdir(json_folder)):
    if not filename.endswith(".json"):
        continue

    filepath = os.path.join(json_folder, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    label_id = data.get("id")

    # Main label fields
    labels_main.append({
        "label_id": label_id,
        "name": data.get("name"),
        "profile": data.get("profile"),
        "contact_info": data.get("contact_info"),
        "data_quality": data.get("data_quality"),
        "uri": data.get("uri"),
        "resource_url": data.get("resource_url")
    })

    # Label images
    for img in data.get("images", []):
        labels_images.append({
            "label_id": label_id,
            "image_type": img.get("type"),
            "image_uri": img.get("uri"),
            "width": img.get("width"),
            "height": img.get("height")
        })

# Export to Parquet
pd.DataFrame(labels_main).to_parquet(os.path.join(output_folder, "labels_main.parquet"), index=False)
pd.DataFrame(labels_images).to_parquet(os.path.join(output_folder, "labels_images.parquet"), index=False)

print("✅ Label flattening complete.")

