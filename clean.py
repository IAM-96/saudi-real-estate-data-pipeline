"""
Bronze -> Silver: Clean and normalize raw quarterly auction CSVs.

Usage:
    python clean.py

Reads all files matching AuctionAgg*.csv in the current directory,
standardizes column names, normalizes Arabic text, derives year_quarter,
and writes silver_auction_data.csv.
"""

import glob
import re

import pandas as pd


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def normalize_arabic(text):
    """Normalize common Arabic character variants to a canonical form."""
    if not isinstance(text, str):
        return text
    # Alef variants -> plain alef
    text = re.sub(r"[إأآٱ]", "ا", text)
    # Teh marbuta -> heh
    text = text.replace("ة", "ه")
    # Remove tatweel (kashida)
    text = text.replace("ـ", "")
    return text.strip()


def load_raw(pattern="AuctionAgg*.csv"):
    """Load all matching quarterly CSVs and combine into one DataFrame."""
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(f"No files matched: {pattern}")
    frames = []
    for path in files:
        df = pd.read_csv(path, encoding="utf-8-sig")
        df["source_file"] = path
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True)
    print(f"Loaded {len(combined):,} rows from {len(files)} file(s).")
    return combined


# ---------------------------------------------------------------------------
# Main transform
# ---------------------------------------------------------------------------

def clean(df):
    # 1. Normalize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    # 2. Rename Arabic / variant headers to English keys
    # (headers as they appear in the quarterly files after step 1)
    rename_map = {
        "السنة": "year",
        "الربع": "quarter",
        "نوع_المزاد": "auction_type",
        "عدد_المزادات": "auction_count",
        "عدد_الأصول": "asset_count",
        "المنطقة": "region",
        "المدينة": "city",
        "نوع_الأصل": "asset_type",
        "نوع_الصك": "deed_type",
        "مجموع_قيمة_البيع": "sales_value",
    }
    missing = set(rename_map) - set(df.columns)
    if missing:
        raise ValueError(f"Source file changed, missing columns: {missing}")
    df = df.rename(columns=rename_map)

    # 3. Normalize Arabic text so spelling variants (جده / جدة) group together.
    #    The spelling as published is kept in city_name for display.
    df["city_name"] = df["city"].str.strip()
    for col in ["auction_type", "region", "city", "asset_type", "deed_type"]:
        df[col] = df[col].apply(normalize_arabic)

    # 4. Cast numeric columns
    for col in ["year", "quarter", "auction_count", "asset_count", "sales_value"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 5. Derive the time dimension (the source has year + quarter, no date)
    df["year_quarter"] = df["year"].astype(str) + "-Q" + df["quarter"].astype(str)

    # 6. Drop fully-empty rows and duplicates
    df = df.dropna(how="all").drop_duplicates()

    print(f"After cleaning: {len(df):,} rows retained.")
    return df


if __name__ == "__main__":
    raw = load_raw()
    cleaned = clean(raw)
    out = "silver_auction_data.csv"
    cleaned.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"Saved -> {out}")
