# Saudi Real Estate Data Pipeline

## Overview

This project turns raw quarterly extracts of Saudi real estate auctions into clean summary tables for analysis. It exists in two versions:

- **Microsoft Fabric (April 2026):** a PySpark notebook on a lakehouse, with raw CSV files in Bronze, one Silver table, and Gold tables by city, by region and over time.
- **pandas (this repo):** the same Bronze, Silver and Gold steps for city and quarter, so anyone can run them without a Fabric workspace.

## Architecture (pandas version)

```mermaid
flowchart TD
    subgraph Bronze["🥉 Bronze — Raw Data"]
        B1[AuctionAgg Q1 2025.csv]
        B2[AuctionAgg Q2 2025.csv]
        B3[AuctionAgg Q3 2025.csv]
        B4[AuctionAgg Q4 2025.csv]
    end

    subgraph Silver["🥈 Silver — Cleaned Data"]
        S1[silver_auction_data.csv]
    end

    subgraph Gold["🥇 Gold — Analytics Tables"]
        G1[city_sales.csv]
        G2[time_trend.csv]
    end

    subgraph Analysis["📊 Analysis"]
        A1[Power BI dashboards, planned]
    end

    B1 & B2 & B3 & B4 --> |clean.py| S1
    S1 --> |aggregate.py| G1 & G2
    G1 & G2 --> A1
```

## Design intent

The project is structured around a Medallion (Bronze/Silver/Gold) mindset:

- Bronze: raw quarterly auction CSV exports, as received
- Silver: cleaning, standardization, and Arabic-text normalization
- Gold: aggregated analytics tables (city sales, time trends)

## What's in this repo today

- `AuctionAggQuarterElectronic Quarter1-4 2025*.csv` — raw quarterly auction data (Bronze)
- `clean.py` — cleans and normalizes raw CSVs → `silver_auction_data.csv`
- `aggregate.py` — aggregates cleaned data → `city_sales.csv` + `time_trend.csv`
- `city_sales.csv` — sales value, auctions and assets by city (Gold)
- `time_trend.csv` — time-series sales trend (Gold)
- `test_pipeline.py` — checks that Gold totals equal the raw files
- `requirements.txt` — Python dependencies

## How to run

```bash
pip install -r requirements.txt
python clean.py       # Bronze → Silver
python aggregate.py   # Silver → Gold
pytest                # Gold totals must equal the raw files
```

The four 2025 files hold 624 rows and SAR 9.05 billion in electronic auction sales across 145 cities.
Auction counts are summed across asset and deed types, so an auction covering several types can be counted more than once.

## Technologies

- Microsoft Fabric lakehouse and PySpark
- Python (pandas) and pytest

## Key insights

- Top cities by total real estate sales
- Time-series trends of real estate sales

## Future work

- Add the Fabric notebook to this repo
- Build dashboards in Power BI

## Author

Ibrahim Abakar
