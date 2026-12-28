# discogs_api_collection_main_bittergrape.py

"""
⚠️ NOTE: This script replaces the original Discogs OAuth test script.

Due to a known limitation in the `discogs_client` library, only 150 items are retrievable
from your user collection using the built-in `.collection_folders[0].releases`.

✅ Therefore, this version uses the raw Discogs API endpoint:
https://api.discogs.com/users/{username}/collection/folders/0/releases

It authenticates using OAuth1 and manually paginates to download your entire collection.
"""

import os
import json
import time
import requests
from pathlib import Path
from dotenv import load_dotenv
from requests_oauthlib import OAuth1

# --- SRP Debug: purge helpers (safe full-refresh) ---
from pathlib import Path
import itertools
# ---------------------------------------------------
...
# --- data_raw purge before fetching ---
def purge_raw_json_outputs():
    """
    Brute-force cleanup: delete all *.json files produced by prior runs
    so that deleted Discogs items do not linger downstream.
    """
    # Adjust only if your SRP root changes
    srp_root = Path("/Users/mattkennedy/Projects/srp")
    raw_root = srp_root / "data_raw"

    # Safety guard: never operate if the expected folder isn't present
    if not raw_root.exists():
        print(f"[purge] Skipped: raw_root not found -> {raw_root}")
        return

    # Target folders that receive raw JSON outputs
    target_dirs = [
        raw_root / "collection",
        raw_root / "releases",
        raw_root / "artists",
        raw_root / "masters",
        raw_root / "labels",
    ]

    removed = 0
    for d in target_dirs:
        # Ensure directory exists (future writes won't fail if it was missing)
        d.mkdir(parents=True, exist_ok=True)

        # Remove only JSON files (both direct and nested, if any)
        for json_path in itertools.chain(d.glob("*.json"), d.glob("**/*.json")):
            try:
                json_path.unlink()
                removed += 1
            except Exception as e:
                print(f"[purge] Could not delete {json_path}: {e}")

    # Also remove the consolidated collection file if present
    full_collection_json = raw_root / "collection" / "bittergrape_collection_full.json"
    if full_collection_json.exists():
        try:
            full_collection_json.unlink()
            removed += 1
        except Exception as e:
            print(f"[purge] Could not delete {full_collection_json}: {e}")

    print(f"[purge] Removed {removed} JSON file(s) from {raw_root}")

# Call purge immediately so it runs before any API calls or writes
purge_raw_json_outputs()
# ---------------------------------------------------------------

# === Load credentials ===
load_dotenv()

CONSUMER_KEY = os.getenv("DISCOGS_CONSUMER_KEY")
CONSUMER_SECRET = os.getenv("DISCOGS_CONSUMER_SECRET")
ACCESS_TOKEN = os.getenv("DISCOGS_ACCESS_TOKEN")
ACCESS_SECRET = os.getenv("DISCOGS_ACCESS_SECRET")

missing_env = [
    name for name, value in {
        "DISCOGS_CONSUMER_KEY": CONSUMER_KEY,
        "DISCOGS_CONSUMER_SECRET": CONSUMER_SECRET,
        "DISCOGS_ACCESS_TOKEN": ACCESS_TOKEN,
        "DISCOGS_ACCESS_SECRET": ACCESS_SECRET,
    }.items() if not value
]
if missing_env:
    raise RuntimeError(f"Missing Discogs credentials in .env: {', '.join(missing_env)}")

# === OAuth1 session ===
auth = OAuth1(CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_SECRET)

# === Request config ===
USERNAME = "bittergrape"
BASE_URL = f"https://api.discogs.com/users/{USERNAME}/collection/folders/0/releases"
HEADERS = {"User-Agent": "DiscogsAPI/1.0 +https://github.com/BuffaloHat/soapy-records-project"}

# === Output path (production) ===
output_path = Path("/Users/mattkennedy/Projects/srp/data_raw/collection/bittergrape_collection_full.json")
output_path.parent.mkdir(parents=True, exist_ok=True)

# === Manual pagination ===
page = 1
per_page = 100
all_items = []

while True:
    url = f"{BASE_URL}?page={page}&per_page={per_page}"
    print(f"Fetching page {page}...")
    response = requests.get(url, headers=HEADERS, auth=auth)
    
    if response.status_code != 200:
        print(f"Request failed: {response.status_code}")
        break

    data = response.json()
    items = data.get("releases", [])
    all_items.extend(items)

    if len(items) < per_page:
        break

    page += 1
    time.sleep(1)  # Respect API rate limits

# === Save to file ===
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(all_items, f, indent=2)

print(f"\n✅ Full collection saved to: {output_path}")
