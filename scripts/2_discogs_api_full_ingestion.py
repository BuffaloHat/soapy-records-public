import os
import time
import json
import requests
from dotenv import load_dotenv
from requests_oauthlib import OAuth1

# --- OAuth Setup ---
load_dotenv()

DISCOGS_CONSUMER_KEY = os.getenv("DISCOGS_CONSUMER_KEY")
DISCOGS_CONSUMER_SECRET = os.getenv("DISCOGS_CONSUMER_SECRET")
DISCOGS_ACCESS_TOKEN = os.getenv("DISCOGS_ACCESS_TOKEN")
DISCOGS_ACCESS_SECRET = os.getenv("DISCOGS_ACCESS_SECRET")

missing_env = [
    name for name, value in {
        "DISCOGS_CONSUMER_KEY": DISCOGS_CONSUMER_KEY,
        "DISCOGS_CONSUMER_SECRET": DISCOGS_CONSUMER_SECRET,
        "DISCOGS_ACCESS_TOKEN": DISCOGS_ACCESS_TOKEN,
        "DISCOGS_ACCESS_SECRET": DISCOGS_ACCESS_SECRET,
    }.items() if not value
]
if missing_env:
    raise RuntimeError(f"Missing Discogs credentials in .env: {', '.join(missing_env)}")

auth = OAuth1(
    DISCOGS_CONSUMER_KEY,
    DISCOGS_CONSUMER_SECRET,
    DISCOGS_ACCESS_TOKEN,
    DISCOGS_ACCESS_SECRET,
)

# --- Constants ---
USERNAME = "bittergrape"
BASE_URL = f"https://api.discogs.com/users/{USERNAME}/collection/folders/0/releases"
HEADERS = {"User-Agent": "DiscogsAPI/1.0 +https://github.com/BuffaloHat/soapy-records-project"}

OUTPUT_DIRS = {
    "collection": "data_raw/collection/",
    "releases": "data_raw/releases/",
    "artists": "data_raw/artists/",
    "masters": "data_raw/masters/",
    "labels": "data_raw/labels/",
}

# Ensure all output folders exist
for path in OUTPUT_DIRS.values():
    os.makedirs(path, exist_ok=True)

# --- Helper: Save JSON to correct folder ---
def save_json(data, category, obj_id):
    filename = os.path.join(OUTPUT_DIRS[category], f"{obj_id}.json")
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# --- Step 1: Fetch full collection releases ---
def fetch_collection_releases():
    print("Fetching collection releases...")
    all_releases = []
    page = 1

    while True:
        response = requests.get(BASE_URL, headers=HEADERS, auth=auth, params={"page": page, "per_page": 100})
        response.raise_for_status()
        data = response.json()
        releases = data["releases"]
        if not releases:
            break

        all_releases.extend(releases)
        print(f"Retrieved page {page} with {len(releases)} releases")
        if page >= data["pagination"]["pages"]:
            break
        page += 1
        time.sleep(1)  # avoid rate limit

    print(f"Total collection releases: {len(all_releases)}")
    return all_releases

# --- Step 2: Loop through collection and pull all related objects ---
def fetch_and_store_all_data(collection):
    seen = {"releases": set(), "artists": set(), "masters": set(), "labels": set()}

    for item in collection:
        instance_id = item["instance_id"]
        date_added = item["date_added"]
        basic_info = item["basic_information"]
        release_id = basic_info["id"]
        master_id = basic_info.get("master_id")
        artists = basic_info.get("artists", [])
        labels = basic_info.get("labels", [])

        # Save collection object with custom metadata
        record = {
            "instance_id": instance_id,
            "date_added": date_added,
            "release": basic_info
        }
        save_json(record, "collection", instance_id)

        # Fetch and save release
        if release_id not in seen["releases"]:
            r = requests.get(f"https://api.discogs.com/releases/{release_id}", headers=HEADERS, auth=auth)
            if r.status_code == 200:
                save_json(r.json(), "releases", release_id)
                seen["releases"].add(release_id)
            time.sleep(1)

        # Fetch and save master
        if master_id and master_id not in seen["masters"]:
            r = requests.get(f"https://api.discogs.com/masters/{master_id}", headers=HEADERS, auth=auth)
            if r.status_code == 200:
                save_json(r.json(), "masters", master_id)
                seen["masters"].add(master_id)
            time.sleep(1)

        # Fetch and save artists
        for artist in artists:
            artist_id = artist.get("id")
            if artist_id and artist_id not in seen["artists"]:
                r = requests.get(f"https://api.discogs.com/artists/{artist_id}", headers=HEADERS, auth=auth)
                if r.status_code == 200:
                    save_json(r.json(), "artists", artist_id)
                    seen["artists"].add(artist_id)
                time.sleep(1)

        # Fetch and save labels
        for label in labels:
            label_id = label.get("id")
            if label_id and label_id not in seen["labels"]:
                r = requests.get(f"https://api.discogs.com/labels/{label_id}", headers=HEADERS, auth=auth)
                if r.status_code == 200:
                    save_json(r.json(), "labels", label_id)
                    seen["labels"].add(label_id)
                time.sleep(1)

# --- Run the script ---
if __name__ == "__main__":
    collection_data = fetch_collection_releases()
    fetch_and_store_all_data(collection_data)
    print("✅ All data downloaded and saved to /data_raw/")
    