"""Aggregate synthetic customer journeys without exporting customer identifiers."""
from collections import defaultdict, Counter
from datetime import datetime, timedelta
from decimal import Decimal
import csv
from pathlib import Path

# Illustrative acquisition costs in RON per session, not real advertising costs.
COST = {"organic": 0, "paid_search": 350, "direct": 0, "email": 0, "social": 180}

def aggregate(directory: Path, lookback_days: int = 30) -> dict:
    def read(name):
        with (directory / f"{name}.csv").open(newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    sessions = read("sessions")
    orders = [r for r in read("orders") if r["status"] == "paid"]
    values = defaultdict(int)
    for row in read("order_items"):
        values[row["order_id"]] += int(Decimal(row["unit_price"]) * 100) * int(row["quantity"])
    by_id = {r["session_id"]: r for r in sessions}
    journeys = defaultdict(list)
    for row in sessions:
        journeys[row["customer_id"]].append((datetime.fromisoformat(row["session_ts"]), int(row["session_id"]), row["channel"]))
    for journey in journeys.values():
        journey.sort()
    channels = {c: {"channel": c, "sessions": 0, "modeled_spend_cents": 0,
                    "first_touch_cents": 0, "conversion_session_cents": 0, "linear_cents": 0,
                    "conversion_orders": 0} for c in COST}
    for row in sessions:
        c = channels[row["channel"]]
        c["sessions"] += 1
        c["modeled_spend_cents"] += COST[row["channel"]]
    paid_by_customer = defaultdict(list)
    for order in orders:
        session = by_id[order["session_id"]]
        cutoff = datetime.fromisoformat(session["session_ts"])
        end = (cutoff, int(session["session_id"]))
        touches = [c for t, sid, c in journeys[order["customer_id"]]
                   if cutoff - timedelta(days=lookback_days) <= t and (t, sid) <= end]
        if not touches:
            raise ValueError("Missing conversion journey")
        amount = values[order["order_id"]]
        channels[touches[0]]["first_touch_cents"] += amount
        channels[session["channel"]]["conversion_session_cents"] += amount
        channels[session["channel"]]["conversion_orders"] += 1
        quotient, remainder = divmod(amount, len(touches))
        for index, channel in enumerate(touches):
            channels[channel]["linear_cents"] += quotient + (index < remainder)
        paid_by_customer[order["customer_id"]].append(datetime.fromisoformat(order["order_ts"]).date())
    # Month-of-first-observed-purchase cohorts, not lifetime customer acquisition.
    cohorts = defaultdict(Counter)
    end_date = max((datetime.fromisoformat(r["session_ts"]).date() for r in sessions), default=None)
    def month_index(day):
        return day.year * 12 + day.month - 1
    for dates in paid_by_customer.values():
        first = min(dates)
        key = first.strftime("%Y-%m")
        cohorts[key]["customers"] += 1
        for offset in {month_index(day) - month_index(first) for day in dates}:
            cohorts[key][offset] += 1
    rows = []
    for key, counts in sorted(cohorts.items()):
        first_index = int(key[:4]) * 12 + int(key[5:]) - 1
        # A month is complete only if the final observed session is in a later month.
        rows.append({"cohort": key, "customers": counts["customers"],
                     "months": [{"offset": offset, "buyers": counts[offset]}
                                for offset in range(3) if end_date and first_index + offset < month_index(end_date)],
                     "month_zero_buyers": counts[0]})
    total = sum(values[o["order_id"]] for o in orders)
    for field in ("first_touch_cents", "conversion_session_cents", "linear_cents"):
        if sum(r[field] for r in channels.values()) != total:
            raise ValueError("Attribution does not reconcile")
    return {"lookback_days": lookback_days, "channels": list(channels.values()),
            "cohorts": rows, "spend_assumptions_cents": COST, "total_revenue_cents": total}
