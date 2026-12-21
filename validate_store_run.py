"""Check receipt arithmetic, references and inventory balances in a store run."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def validate(root: Path):
    windows = sorted((root / "windows").iterdir())
    if not windows:
        raise ValueError("No generated windows found")
    catalog = {r["sku"]: r for r in read_rows(root / "products.csv")}
    stock, counts = Counter(), Counter()
    seen = {kind: set() for kind in ("transaction", "item", "movement")}
    sales, sold_items = {}, {}
    previous_end = None

    def unique(kind, value):
        if not value or value in seen[kind]:
            raise ValueError(f"Missing or duplicate {kind} ID {value}")
        seen[kind].add(value)

    for window in windows:
        manifest = json.loads((window / "manifest.json").read_text(encoding="utf-8"))
        start = datetime.fromisoformat(manifest["window_start"])
        if previous_end and start < previous_end:
            raise ValueError(f"Overlapping window {window.name}")
        previous_end = start + timedelta(hours=1)
        data = {name: read_rows(window / f"{name}.csv") for name in manifest["rows"]}
        for name, rows in data.items():
            if len(rows) != manifest["rows"][name]:
                raise ValueError(f"Row count mismatch for {window.name}/{name}")
        by_transaction = defaultdict(list)
        for item in data["transaction_items"]:
            unique("item", item["item_id"])
            if item["sku"] not in catalog:
                raise ValueError(f"Unknown SKU {item['sku']}")
            product = catalog[item["sku"]]
            if any(item[key] != product[key] for key in ("brand", "product_name", "pack_size", "unit", "barcode")):
                raise ValueError(f"Product label mismatch {item['item_id']}")
            qty, paid = int(item["quantity"]), int(item["unit_paid_paise"])
            if qty * paid != int(item["line_total_paise"]):
                raise ValueError(f"Line total mismatch {item['item_id']}")
            if int(item["mrp_paise"]) * qty - int(item["discount_paise"]) != qty * paid:
                raise ValueError(f"Line discount mismatch {item['item_id']}")
            by_transaction[item["transaction_id"]].append(item)
        sale_lines = {}
        for txn in data["transactions"]:
            tid = txn["transaction_id"]
            unique("transaction", tid)
            when = datetime.fromisoformat(txn["occurred_at"])
            if not start <= when < previous_end:
                raise ValueError(f"Transaction outside window {tid}")
            lines = by_transaction.pop(tid, [])
            if len(lines) != int(txn["line_count"]):
                raise ValueError(f"Line count mismatch {tid}")
            if sum(int(x["quantity"]) for x in lines) != int(txn["unit_count"]):
                raise ValueError(f"Unit count mismatch {tid}")
            net = sum(int(x["line_total_paise"]) for x in lines)
            discount = sum(int(x["discount_paise"]) for x in lines)
            if (net != int(txn["net_paise"]) or discount != int(txn["discount_paise"])
                    or net + discount != int(txn["gross_paise"])):
                raise ValueError(f"Receipt totals mismatch {tid}")
            if txn["transaction_type"] == "SALE":
                sales[tid] = when
                for line in lines:
                    sold_items[line["item_id"]] = (tid, line["sku"], int(line["unit_paid_paise"]))
                    sale_lines[line["item_id"]] = (line["sku"], -int(line["quantity"]))
            elif txn["transaction_type"] == "RETURN":
                original = txn["original_transaction_id"]
                if original not in sales or sales[original] > when:
                    raise ValueError(f"Return without prior sale {tid}")
                for line in lines:
                    source_id = tid.removeprefix("RET-")
                    if source_id not in sold_items or sold_items[source_id] != (
                            original, line["sku"], int(line["unit_paid_paise"])):
                        raise ValueError(f"Return line does not match sale {tid}")
            else:
                raise ValueError(f"Unknown transaction type {tid}")
            counts[txn["transaction_type"]] += 1
            counts["net_paise"] += net
        if by_transaction:
            raise ValueError("Items reference missing transactions")
        for movement in data["inventory_movements"]:
            unique("movement", movement["movement_id"])
            sku, change = movement["sku"], int(movement["quantity_change"])
            if sku not in catalog:
                raise ValueError(f"Unknown inventory SKU {sku}")
            stock[sku] += change
            if stock[sku] < 0 or stock[sku] != int(movement["stock_after"]):
                raise ValueError(f"Inventory balance mismatch for {sku}")
            if movement["movement_type"] == "SALE":
                if sale_lines.pop(movement["reference_id"], None) != (sku, change):
                    raise ValueError(f"Sale movement mismatch {movement['movement_id']}")
        if sale_lines:
            raise ValueError("Sale lines missing inventory movements")
        for traffic in data["hourly_traffic"]:
            if not 0 <= int(traffic["completed_sales"]) <= int(traffic["checkout_visitors"]) <= int(traffic["visitors"]):
                raise ValueError(f"Invalid traffic counts {window.name}")
            counts["visitors"] += int(traffic["visitors"])
        counts["windows"] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Simulation output directory")
    args = parser.parse_args()
    try:
        counts = validate(args.run)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"Validation failed: {exc}\n")
    print(f"Valid windows={counts['windows']} visitors={counts['visitors']} "
          f"sales={counts['SALE']} returns={counts['RETURN']} net_INR={counts['net_paise'] / 100:.2f}")


if __name__ == "__main__":
    main()
