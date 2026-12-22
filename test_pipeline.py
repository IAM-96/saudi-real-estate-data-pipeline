"""Run with: pytest"""
import pandas as pd

from aggregate import build_city_sales, build_time_trend
from clean import clean, load_raw


def test_gold_totals_match_raw_files():
    raw = load_raw()
    raw_total = raw["مجموع_قيمة_البيع"].sum()
    silver = clean(raw)
    assert abs(build_city_sales(silver)["total_sales_value"].sum() - raw_total) < 1
    assert abs(build_time_trend(silver)["total_sales_value"].sum() - raw_total) < 1


def test_spelling_variants_become_one_city():
    silver = clean(load_raw())
    cities = build_city_sales(silver)["city"]
    assert "جدة" in set(cities) and "جده" not in set(cities)


def test_committed_gold_files_are_current():
    silver = clean(load_raw())
    committed = pd.read_csv("city_sales.csv", encoding="utf-8-sig")
    fresh = build_city_sales(silver)
    assert list(committed["city"]) == list(fresh["city"])
    assert (committed["total_sales_value"] - fresh["total_sales_value"]).abs().max() < 1
