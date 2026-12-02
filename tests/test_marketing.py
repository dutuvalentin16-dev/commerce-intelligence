from commerce_pipeline.generate_sample_data import generate, write_csv
from commerce_pipeline.marketing import aggregate, COST
import csv
from decimal import Decimal

def test_attribution_reconciles_to_independent_paid_items(tmp_path):
    write_csv(generate(), tmp_path)
    result = aggregate(tmp_path)
    with (tmp_path / "orders.csv").open() as f:
        paid = {r["order_id"] for r in csv.DictReader(f) if r["status"] == "paid"}
    with (tmp_path / "order_items.csv").open() as f:
        expected = sum(int(Decimal(r["unit_price"])*100)*int(r["quantity"])
                       for r in csv.DictReader(f) if r["order_id"] in paid)
    for field in ("first_touch_cents", "conversion_session_cents", "linear_cents"):
        assert sum(r[field] for r in result["channels"]) == expected
    assert sum(r["conversion_orders"] for r in result["channels"]) == len(paid)
    assert sum(r["sessions"] for r in result["channels"]) == 1100
    assert all(r["modeled_spend_cents"] == r["sessions"] * COST[r["channel"]] for r in result["channels"])
    assert all(m["buyers"] <= c["customers"] for c in result["cohorts"] for m in c["months"])
    assert aggregate(tmp_path) == result

def test_no_future_touch_and_exact_cent_split(tmp_path):
    write_csv({
        "customers": [{"customer_id":1,"signup_date":"2025-01-01","region":"Example"}],
        "products": [{"product_id":1,"category":"Example","unit_cost":"0.10"}],
        "sessions": [{"session_id":i,"customer_id":1,"session_ts":f"2026-01-0{i}T00:00:00+00:00","channel":c,"landing_page":"/"}
                     for i,c in enumerate(["organic","paid_search","social"],1)],
        "orders": [{"order_id":1,"customer_id":1,"session_id":2,"order_ts":"2026-01-02T00:02:00+00:00","status":"paid"}],
        "order_items": [{"order_item_id":1,"order_id":1,"product_id":1,"quantity":1,"unit_price":"1.01"}],
    }, tmp_path)
    rows = {r["channel"]: r for r in aggregate(tmp_path)["channels"]}
    assert rows["organic"]["first_touch_cents"] == 101
    assert rows["paid_search"]["conversion_session_cents"] == 101
    assert rows["organic"]["linear_cents"] == 51
    assert rows["paid_search"]["linear_cents"] == 50
    assert rows["social"]["linear_cents"] == 0
