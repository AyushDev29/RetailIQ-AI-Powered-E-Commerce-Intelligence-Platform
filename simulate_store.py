"""Generate and resume hourly physical-store simulation windows."""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import tempfile
import time
from dataclasses import asdict
from datetime import date, datetime, timedelta
from pathlib import Path

from simulator.store_simulator import IST, ROOT, Store, StoreSimulator, load_catalog

COLUMNS = {
    "transactions": ["transaction_id", "store_id", "occurred_at", "transaction_type",
                     "original_transaction_id", "customer_id", "payment_method", "line_count",
                     "unit_count", "gross_paise", "discount_paise", "net_paise"],
    "transaction_items": ["item_id", "transaction_id", "sku", "brand", "product_name", "pack_size", "unit", "barcode", "batch_id", "expiry_date",
                          "quantity", "mrp_paise", "shelf_price_paise", "unit_paid_paise",
                          "discount_paise", "line_total_paise"],
    "inventory_movements": ["movement_id", "store_id", "occurred_at", "sku", "batch_id",
                            "movement_type", "quantity_change", "stock_after", "reference_id"],
    "hourly_traffic": ["store_id", "hour_start", "visitors", "checkout_visitors",
                       "completed_sales", "sale_event"],
}


def write_json(path: Path, data: dict):
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, separators=(",", ":"))


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def replace_with_retry(source: Path, destination: Path):
    # Windows indexing or antivirus can briefly hold a newly written file open.
    for attempt in range(7):
        try:
            os.replace(source, destination)
            return
        except PermissionError:
            if attempt == 6:
                raise
            time.sleep(0.05 * 2 ** attempt)


def save_state(path: Path, state: dict):
    temporary = path.with_suffix(".tmp")
    write_json(temporary, state)
    replace_with_retry(temporary, path)


def write_catalog(output: Path, products, store: Store, seed: int):
    rows = [{"sku": p.sku, "department": p.department, "category": p.category,
             "brand": p.brand, "product_name": p.name, "pack_size": p.pack_size,
             "unit": p.unit, "brand_country": p.brand_country, "market_presence": p.market_presence,
             "country_of_manufacture": p.manufacture_country, "barcode": p.barcode,
             "mrp_paise": p.mrp, "shelf_price_paise": p.price, "price_basis": p.price_basis,
             "price_city": p.price_city, "price_retailer": p.price_retailer,
             "price_checked_on": p.price_checked_on, "price_source_url": p.price_source_url,
             "shelf_life_days": p.shelf_life_days, "temperature_zone": p.zone,
             "target_stock": p.target_stock, "demand_weight": p.weight} for p in products]
    with (output / "products.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write_json(output / "store_profile.json", {**asdict(store), "seed": seed, "timezone": "Asia/Kolkata"})


def write_window(destination: Path, rows: dict, state: dict, stamp: datetime, elapsed: float):
    temporary = Path(tempfile.mkdtemp(prefix=".window-", dir=destination.parent))
    try:
        for name, columns in COLUMNS.items():
            with (temporary / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=columns)
                writer.writeheader()
                writer.writerows(rows[name])
        write_json(temporary / "state_after.json", state)
        write_json(temporary / "manifest.json", {
            "window_start": stamp.isoformat(), "timezone": "Asia/Kolkata",
            "rows": {name: len(values) for name, values in rows.items()},
            "elapsed_seconds": round(elapsed, 3),
        })
        replace_with_retry(temporary, destination)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, help="First day, YYYY-MM-DD, for a new run")
    parser.add_argument("--hours", type=int, default=13, help="Number of open hours to advance")
    parser.add_argument("--store-id", default="MUM001")
    parser.add_argument("--city", default="Mumbai")
    parser.add_argument("--visitors", type=int, default=2200, help="Baseline weekday visitors")
    parser.add_argument("--opens", type=int, default=9, help="Opening hour in local time")
    parser.add_argument("--closes", type=int, default=22, help="Closing hour in local time")
    parser.add_argument("--conversion", type=float, default=0.74, help="Fraction of visitors attempting checkout")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, help="Output directory, defaults under output/store_simulation")
    parser.add_argument("--catalog", type=Path, action="append", help="Catalog CSV; repeat to load multiple files")
    parser.add_argument("--live", action="store_true", help="Generate completed hours only, up to the current time")
    args = parser.parse_args()
    if args.hours < 1:
        parser.error("--hours must be positive")

    store = Store(store_id=args.store_id, city=args.city, weekday_visitors=args.visitors,
                  opens=args.opens, closes=args.closes, conversion=args.conversion)
    products = load_catalog(args.catalog)
    simulator = StoreSimulator(products, store, args.seed)
    output = args.output or ROOT / "output" / "store_simulation" / store.store_id
    windows = output / "windows"
    windows.mkdir(parents=True, exist_ok=True)
    state_path = output / "state.json"
    if state_path.exists():
        if args.start:
            parser.error("--start is for a new output directory; omit it to resume")
        state = read_json(state_path)
        simulator.validate_state(state)
    else:
        start_day = args.start or datetime.now(IST).date()
        start = datetime.combine(start_day, datetime.min.time(), tzinfo=IST).replace(hour=store.opens)
        state = simulator.initial_state(start)
        save_state(state_path, state)
    write_catalog(output, products, store, args.seed)

    generated = 0
    while generated < args.hours:
        stamp = datetime.fromisoformat(state["next_hour"])
        if args.live and stamp + timedelta(hours=1) > datetime.now(IST):
            break
        destination = windows / stamp.strftime("%Y-%m-%dT%H")
        if destination.exists():
            # Recover a window committed just before an interrupted state update.
            manifest = read_json(destination / "manifest.json")
            recovered = read_json(destination / "state_after.json")
            simulator.validate_state(recovered)
            if manifest["window_start"] != stamp.isoformat():
                raise RuntimeError(f"Unexpected window at {destination}")
            state = recovered
            save_state(state_path, state)
            continue
        started = time.perf_counter()
        rows = simulator.simulate_hour(state)
        elapsed = time.perf_counter() - started
        write_window(destination, rows, state, stamp, elapsed)
        save_state(state_path, state)
        generated += 1
        print(f"{stamp.isoformat()}  sales={rows['hourly_traffic'][0]['completed_sales']}  "
              f"items={len(rows['transaction_items'])}  {elapsed:.2f}s")
    print(f"Generated {generated} window(s). Next hour {state['next_hour']}. Output {output}")


if __name__ == "__main__":
    main()
