"""
Silver -> Gold: Aggregate cleaned auction data into analytics tables.

Usage:
    python aggregate.py

Reads silver_auction_data.csv (produced by clean.py) and writes:
  city_sales.csv    -- total sales value, auctions and assets by city
  time_trend.csv    -- quarterly sales trend with QoQ growth rate
"""

import pandas as pd


# ---------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------

def load_silver(path="silver_auction_data.csv"):
    df = pd.read_csv(path, encoding="utf-8-sig")
    print(f"Loaded {len(df):,} cleaned rows from {path}")
    return df


# ---------------------------------------------------------------------------
# Gold table 1: city_sales
# ---------------------------------------------------------------------------

def display_name(names):
    """Pick one published spelling per city, preferring the correct teh marbuta (جدة over جده)."""
    counts = names.value_counts()
    return max(counts.index, key=lambda n: (n.count("ة"), counts[n]))


def build_city_sales(df):
    """Total sales value, auctions and assets per city, highest sales first."""
    agg = (
        df.groupby("city")
        .agg(
            city_name=("city_name", display_name),
            total_sales_value=("sales_value", "sum"),
            total_auctions=("auction_count", "sum"),
            total_assets=("asset_count", "sum"),
        )
        .sort_values("total_sales_value", ascending=False)
        .reset_index(drop=True)
        .rename(columns={"city_name": "city"})
    )
    agg["rank"] = agg.index + 1
    agg["total_sales_value"] = agg["total_sales_value"].round(2)
    return agg


# ---------------------------------------------------------------------------
# Gold table 2: time_trend
# ---------------------------------------------------------------------------

def build_time_trend(df):
    """Quarterly sales totals with quarter-over-quarter growth."""
    agg = (
        df.groupby("year_quarter", as_index=False)
        .agg(
            total_sales_value=("sales_value", "sum"),
            total_auctions=("auction_count", "sum"),
            total_assets=("asset_count", "sum"),
        )
        .sort_values("year_quarter")
        .reset_index(drop=True)
    )
    agg["sales_qoq_pct"] = agg["total_sales_value"].pct_change().mul(100).round(2)
    agg["total_sales_value"] = agg["total_sales_value"].round(2)
    return agg


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    df = load_silver()

    city_sales = build_city_sales(df)
    city_sales.to_csv("city_sales.csv", index=False, encoding="utf-8-sig")
    print(f"Saved city_sales.csv  ({len(city_sales)} cities)")

    time_trend = build_time_trend(df)
    time_trend.to_csv("time_trend.csv", index=False, encoding="utf-8-sig")
    print(f"Saved time_trend.csv  ({len(time_trend)} quarters)")

    print("\nTop 5 cities by sales:")
    print(city_sales[["rank", "city", "total_sales_value"]].head().to_string(index=False))
