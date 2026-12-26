"""Deterministic sample data for previewing the dashboard without a database."""
import csv
import random
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from .data import IST


def demo_dashboard(store=None, period="day"):
    if store and store != "MUM001":
        raise ValueError("Unknown store")
    catalog_path = Path(__file__).resolve().parent.parent / "data" / "retail_products.csv"
    with catalog_path.open(encoding="utf-8-sig", newline="") as handle:
        catalog = list(csv.DictReader(handle))
    today = datetime.now(IST).date()
    rng = random.Random(41)
    records = []
    for offset in range(13, -1, -1):
        day = today - timedelta(days=offset)
        for hour in range(9, 20):
            sales = rng.randint(65, 120) + (22 if hour in (12, 17, 18) else 0)
            returns = int(rng.random() < 0.35)
            units = 0
            revenue = 0
            by_product = defaultdict(lambda: [0, 0])
            for _ in range(sales * 4):
                index = rng.randrange(len(catalog))
                product = catalog[index]
                quantity = rng.choice((1, 1, 1, 2, 3))
                amount = round(float(product["store_price_inr"]) * quantity * 100)
                by_product[index][0] += quantity
                by_product[index][1] += amount
                units += quantity
                revenue += amount
            if returns:
                revenue -= 9900
                units -= 1
            records.append({
                "day": day, "hour": hour, "sales": sales, "returns": returns,
                "units": units, "revenue": revenue, "visitors": round(sales * rng.uniform(1.3, 1.7)),
                "products": by_product,
            })
    days = 14 if period == "all" else 7 if period == "week" else 1
    selected = [r for r in records if r["day"] > today - timedelta(days=days)]
    prior = [r for r in records if today - timedelta(days=days * 2) < r["day"] <= today - timedelta(days=days)]

    def totals(entries):
        result = {key: sum(r[key] for r in entries) for key in ("sales", "returns", "units", "visitors")}
        result["revenue"] = sum(r["revenue"] for r in entries) / 100
        result["average_bill"] = result["revenue"] / result["sales"] if result["sales"] else 0
        return result

    product_totals = defaultdict(lambda: [0, 0])
    series = defaultdict(lambda: [0, 0])
    for record in selected:
        label = record["day"].isoformat() + (f'T{record["hour"]:02}:00:00' if period == "day" else "T00:00:00")
        series[label][0] += record["revenue"] / 100
        series[label][1] += record["sales"]
        for index, (quantity, amount) in record["products"].items():
            product_totals[index][0] += quantity
            product_totals[index][1] += amount
    departments = defaultdict(float)
    products = []
    inventory = []
    for index, p in enumerate(catalog):
        quantity, amount = product_totals[index]
        departments[p["department"]] += amount / 100
        info = {"sku": p["sku"], "name": p["product_name"], "brand": p["brand"], "department": p["department"]}
        products.append({**info, "units": quantity, "revenue": amount / 100})
        target = max(int(p["starting_stock"]), 1)
        stock = round(target * (0.12 if index % 7 == 0 else 0.35 + (index % 6) * 0.1))
        inventory.append({**info, "stock": stock, "target": target})
    total_sales = sum(r["sales"] for r in selected)
    return {
        "mode": "demo", "stores": [{"store_id": "MUM001", "city": "Mumbai"}],
        "period": period, "anchor": today.isoformat(), "updated": datetime.now(IST).isoformat(),
        "metrics": totals(selected), "previous": totals(prior) if prior and period != "all" else None,
        "series": [{"label": k, "revenue": v[0], "sales": v[1]} for k, v in sorted(series.items())],
        "departments": [{"name": k, "revenue": v} for k, v in sorted(departments.items(), key=lambda x: -x[1])],
        "products": sorted(products, key=lambda x: -x["revenue"])[:12],
        "payments": [{"name": name, "sales": round(total_sales * share)} for name, share in
                     (("UPI", 0.58), ("Card", 0.25), ("Cash", 0.17))],
        "inventory": sorted(inventory, key=lambda x: x["stock"] / x["target"]),
    }
