#!/usr/bin/env python3
"""
SRP: Excel → Parquet converter for personal Vinyl Collection

- Reads the "Collection" worksheet from the Excel workbook
- Drops the first 10 rows (header/title rows)
- Selects and renames specific columns (replacing "/" with space)
- Cleans and enforces types
- Writes Parquet to data_raw/personal_raw/vinyl_collection.parquet

"""

from pathlib import Path
import pandas as pd
import duckdb

# ====== CONFIG ======
EXCEL_PATH = Path("/Users/mattkennedy/Documents/Z Fun Stuff/Vinyl Collection.xlsx")
SHEET_NAME = "Collection"
SKIP_ROWS = 10  # drop first 10 rows
OUTPUT_PATH = Path("/Users/mattkennedy/Projects/srp/data_raw/personal_raw/vinyl_collection.parquet")

# Exact columns (as they appear after skipping rows) to keep, in order
SOURCE_COLS = [
    "Artist",
    "Title",
    "Price",
    "Price OTD",
    "Price/Record",
    "Records",
    "release_id",
    "Original/Reissue",
]

# Column rename map (and "/" → " " for safety)
RENAME_MAP = {
    "Artist": "Artist",
    "Title": "Title",
    "Price": "Price",
    "Price OTD": "Price OTD",
    "Price/Record": "Price Record",
    "Records": "Records",
    "release_id": "release_id",
    "Original/Reissue": "Original Reissue",
}

# ====== HELPERS ======
def _clean_money_to_float(s: pd.Series) -> pd.Series:
    """Convert strings like '$1,234.50' or '  12 ' to float. Empty/invalid → NaN."""
    if s.dtype.kind in "biufc":
        return s.astype(float)
    return (
        s.astype(str)
         .str.strip()
         .str.replace(",", "", regex=False)
         .str.replace("$", "", regex=False)
         .str.replace("USD", "", regex=False)
         .str.replace("\u00A0", "", regex=False)  # non-breaking space
         .replace({"": None})
         .apply(lambda x: float(x) if x is not None and x.strip() != "" else None)
    )

def _clean_int(s: pd.Series, dropna: bool = False) -> pd.Series:
    """Coerce to integer; non-numeric → NaN. If dropna, NaNs will be handled by caller."""
    out = pd.to_numeric(s, errors="coerce").astype("Int64")
    return out

def main() -> None:
    # 1) Read Excel (requires 'openpyxl' for .xlsx)
    df = pd.read_excel(
        EXCEL_PATH,
        sheet_name=SHEET_NAME,
        header=0,
        dtype=str,          # read everything as string first; we will coerce types
        skiprows=SKIP_ROWS  # drop the first 10 rows
    )

    # 2) Keep only the columns we care about (in order)
    missing = [c for c in SOURCE_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Expected columns missing from sheet: {missing}")
    df = df[SOURCE_COLS].copy()

    # 3) Rename columns (and normalize any "/" to spaces)
    df.rename(columns=RENAME_MAP, inplace=True)
    df.columns = [c.replace("/", " ") for c in df.columns]

    # 4) Trim whitespace for string columns
    for c in ["Artist", "Title", "Original Reissue"]:
        df[c] = df[c].astype(str).str.strip()

    # 5) Prices → float
    for c in ["Price", "Price OTD", "Price Record"]:
        df[c] = _clean_money_to_float(df[c])

    # 6) Integers
    #    - release_id is asserted non-null by your upstream checks; still coerce and fail fast if any slipped through
    #    - previous code incorrectly dropped bad rows; this version raises an error instead
    df["release_id"] = _clean_int(df["release_id"])
    bad_release = df["release_id"].isna().sum()
    if bad_release > 0:
        bad_rows = df[df["release_id"].isna()][["Artist", "Title", "release_id"]]
        print("[ERROR] Invalid release_id in these rows:")
        print(bad_rows)
        raise ValueError(
            f"{bad_release} rows have invalid release_id; fix them in Excel and rerun."
        )

    # Records: coerce to int but allow NULLs if present
    df["Records"] = _clean_int(df["Records"])

    # Final hard types (note: pandas nullable dtypes preserve nulls)
    df["Price"] = df["Price"].astype("Float64")
    df["Price OTD"] = df["Price OTD"].astype("Float64")
    df["Price Record"] = df["Price Record"].astype("Float64")
    df["release_id"] = df["release_id"].astype("Int64")
    df["Records"] = df["Records"].astype("Int64")
    df["Artist"] = df["Artist"].astype("string")
    df["Title"] = df["Title"].astype("string")
    df["Original Reissue"] = df["Original Reissue"].astype("string")

    # 7) Ensure output folder exists
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # 8) Write Parquet using DuckDB to avoid pyarrow/fastparquet dependency
    duckdb.register("vinyl_df", df)
    duckdb.sql(f"COPY vinyl_df TO '{OUTPUT_PATH.as_posix()}' (FORMAT PARQUET);")
    duckdb.unregister("vinyl_df")

    # 9) Simple summary in stdout
    print("✅ Wrote Parquet:", OUTPUT_PATH)
    print("   Rows:", len(df))
    print("   Columns:", list(df.columns))

if __name__ == "__main__":
    main()
