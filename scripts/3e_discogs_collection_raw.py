# discogs_flatten_collection_main_bittergrape.py

import json
import pandas as pd
from pathlib import Path

# === Input/Output Paths ===
input_file = Path("data_raw/collection/bittergrape_collection_full.json")
output_file = Path("data_raw/discogs_raw/collection_main_bittergrape.parquet")
output_file.parent.mkdir(parents=True, exist_ok=True)

# === Load JSON ===
with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

records = []

for item in data:
    basic = item.get("basic_information", {})

    # Extract condition from first note
    notes = item.get("notes", [])
    condition_note = None
    if isinstance(notes, list) and notes:
        condition_note = next(
            (n.get("value") for n in notes if isinstance(n, dict) and "value" in n),
            None
        )

    records.append({
        "instance_id": item.get("instance_id"),
        "folder_id": item.get("folder_id"),
        "rating": item.get("rating"),
        "date_added": item.get("date_added"),
        "release_id": basic.get("id"),
        "master_id": basic.get("master_id"),
        "title": basic.get("title"),
        "year": basic.get("year"),
        "label": ", ".join([label.get("name", "") for label in basic.get("labels", [])]),
        "format": ", ".join([fmt.get("name", "") for fmt in basic.get("formats", [])]),
        "country": ", ".join([fmt.get("country", "") for fmt in basic.get("formats", []) if "country" in fmt]),
        "catalog_number": ", ".join([label.get("catno", "") for label in basic.get("labels", [])]),
        "genre": ", ".join(basic.get("genres", [])),
        "style": ", ".join(basic.get("styles", [])),
        "condition": condition_note
    })

# === Save as Parquet ===
df = pd.DataFrame(records)
df.to_parquet(output_file, index=False)
print(f"\n✅ Flattened data written to: {output_file}")
