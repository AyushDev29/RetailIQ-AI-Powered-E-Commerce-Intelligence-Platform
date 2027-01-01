"""Deterministic, inventory-aware simulation of a physical retail store."""
from __future__ import annotations

import csv
import hashlib
import math
import random
from itertools import accumulate
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
ROOT = Path(__file__).resolve().parents[1]


def seed_for(*parts: object) -> int:
    data = "|".join(map(str, parts)).encode("utf-8")
    return int.from_bytes(hashlib.blake2b(data, digest_size=8).digest(), "big")


def paise(value: str) -> int:
    try:
        return int((Decimal(value) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid price: {value!r}") from exc


@dataclass(frozen=True)
class Product:
    sku: str
    department: str
    category: str
    brand: str
    name: str
    pack_size: str
    unit: str
    mrp: int
    price: int
    shelf_life_days: int
    zone: str
    target_stock: int
    weight: float
    barcode: str
    price_basis: str
    brand_country: str
    market_presence: str
    manufacture_country: str
    price_city: str
    price_retailer: str
    price_checked_on: str
    price_source_url: str


def load_catalog(paths=None) -> list[Product]:
    paths = paths or [ROOT / "data/retail_products.csv", ROOT / "data/retail_catalog_assumptions.csv"]
    products = []
    seen = set()
    for path in paths:
        with Path(path).open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                # Unpriced catalog placeholders cannot be sold until priced.
                if row["mrp_inr"] in ("", "Unknown") or row["store_price_inr"] in ("", "Unknown"):
                    continue
                sku = row["sku"]
                if sku in seen:
                    raise ValueError(f"Duplicate SKU {sku}")
                seen.add(sku)
                mrp, price = paise(row["mrp_inr"]), paise(row["store_price_inr"])
                stock, life, weight = int(row["starting_stock"]), int(row["shelf_life_days"]), float(row["demand_weight"])
                if not (0 < price <= mrp and stock > 0 and life > 0 and weight > 0):
                    raise ValueError(f"Invalid catalog values for {sku}")
                products.append(Product(
                    sku, row["department"], row["category"], row["brand"],
                    row["product_name"], row["pack_size"], row["unit"], mrp, price,
                    life, row["temperature_zone"], stock, weight, row.get("barcode", ""),
                    row.get("price_basis") or f'{row.get("price_retailer", "")} {row.get("price_city", "")} {row.get("price_checked_on", "")}'.strip(),
                    row.get("brand_country", "Unknown"), row.get("market_presence", "Unverified"),
                    row.get("country_of_manufacture", "Unknown"), row.get("price_city", "Mumbai"),
                    row.get("price_retailer", ""), row.get("price_checked_on", ""),
                    row.get("price_source_url", ""),
                ))
    if not products:
        raise ValueError("Catalog has no priced products")
    return products


@dataclass(frozen=True)
class Store:
    store_id: str = "MUM001"
    city: str = "Mumbai"
    opens: int = 9
    closes: int = 22
    weekday_visitors: int = 2200
    conversion: float = 0.74

    def __post_init__(self):
        if not self.store_id.isalnum() or not 0 <= self.opens < self.closes <= 24:
            raise ValueError("Use an alphanumeric store ID and opening hours within one day")
        if self.weekday_visitors <= 0 or not 0 <= self.conversion <= 1:
            raise ValueError("Invalid traffic or conversion setting")


class StoreSimulator:
    """Advance one store in chronological hours. State is JSON serializable."""

    def __init__(self, products: list[Product], store: Store = Store(), seed: int = 42,
                 demand_weight_power: float = 1.0, branch_preference: bool = False):
        self.products = products
        self.by_sku = {p.sku: p for p in products}
        self.store = store
        self.seed = seed
        if demand_weight_power <= 0:
            raise ValueError("Demand weight power must be positive")
        self.demand_weights = {}
        for p in products:
            weight = p.weight ** demand_weight_power
            if branch_preference:
                # Stable, small branch-by-product preference differences; this is
                # still repeatable for a retry of the same branch and timestamp.
                adjustment = 0.85 + (seed_for(store.store_id, p.sku, "local-demand") % 3001) / 10000
                weight *= adjustment
            self.demand_weights[p.sku] = weight
        self.departments = sorted({p.department for p in products})
        self._pool_day = None
        self._daily_pools = {}

    def _pools_for_day(self, day, promotions):
        if self._pool_day == day:
            return self._daily_pools
        pools = {}
        for anchor in [""] + self.departments:
            # A basket's first department influences subsequent purchases.
            weights = []
            for p in self.products:
                affinity = 1.0
                if anchor and p.department == anchor:
                    affinity = 2.6
                elif anchor and self._related(anchor, p.department):
                    affinity = 1.8
                seasonal = 1.0
                if day.month in (3, 4, 5, 6) and (p.department == "Beverages" or p.category == "Ice Cream"):
                    seasonal *= 1.35
                if day.month in (6, 7) and p.department == "Stationery":
                    seasonal *= 1.45
                if day.month in (11, 12, 1) and p.category in ("Tea", "Ghee"):
                    seasonal *= 1.18
                weights.append(self.demand_weights[p.sku] * affinity * seasonal
                               * (1 + promotions[p.sku] * 0.025))
            pools[anchor] = (self.products, list(accumulate(weights)))
        self._pool_day, self._daily_pools = day, pools
        return pools

    @staticmethod
    def _related(a: str, b: str) -> bool:
        groups = [
            {"Food & Staples", "Packaged Food", "Dairy & Chilled", "Fresh Produce", "Edible Oils", "Beverages"},
            {"Home Care", "Kitchenware", "Home Textiles"},
            {"Personal Care", "Baby Care"},
            {"Apparel", "Footwear", "Home Textiles"},
        ]
        return any(a in g and b in g for g in groups)

    def next_open_hour(self, stamp: datetime) -> datetime:
        stamp = stamp.astimezone(IST).replace(minute=0, second=0, microsecond=0)
        if stamp.hour < self.store.opens:
            return stamp.replace(hour=self.store.opens)
        if stamp.hour >= self.store.closes:
            return (stamp + timedelta(days=1)).replace(hour=self.store.opens)
        return stamp

    def initial_state(self, start: datetime) -> dict:
        start = self.next_open_hour(start)
        if start.hour != self.store.opens:
            raise ValueError("A new simulation must start at store opening")
        return {
            "version": 2, "store": self.store.__dict__, "seed": self.seed,
            "catalog_fingerprint": str(seed_for(*(repr(p) for p in self.products))),
            "next_hour": start.isoformat(), "opened_on": None,
            "lots": {p.sku: [] for p in self.products}, "pending_returns": [],
        }

    def validate_state(self, state: dict):
        expected = str(seed_for(*(repr(p) for p in self.products)))
        if (state.get("version") != 2 or state.get("store") != self.store.__dict__
                or state.get("seed") != self.seed or state.get("catalog_fingerprint") != expected):
            raise ValueError("State belongs to a different store, seed, or catalog. Use a new output directory.")

    def _stock(self, state: dict, sku: str) -> int:
        return sum(lot["qty"] for lot in state["lots"][sku])

    def promotions_for_hour(self, state, stamp, sale_event):
        """Default promotions for the original single-store simulation."""
        promo = {}
        for p in self.products:
            prng = random.Random(seed_for(self.seed, stamp.date(), p.sku, "promotion"))
            promo[p.sku] = prng.choices([0, 5, 10, 15], weights=[82, 10, 6, 2] if not sale_event else [55, 25, 15, 5])[0]
        return promo

    def adjust_buyers(self, state, stamp, buyers):
        return buyers

    def weekend_traffic_multiplier(self, stamp):
        return 1.32 if stamp.weekday() >= 5 else 1.0

    def _movement(self, state, rows, stamp, sku, batch, kind, qty, reference):
        rows.append({
            "movement_id": f"{reference}-{len(rows):07d}",
            "store_id": self.store.store_id, "occurred_at": stamp.isoformat(),
            "sku": sku, "batch_id": batch, "movement_type": kind,
            "quantity_change": qty, "stock_after": self._stock(state, sku),
            "reference_id": reference,
        })

    def _open_day(self, state, stamp, movements):
        day = stamp.date()
        first = state["opened_on"] is None
        for p in self.products:
            lots = state["lots"][p.sku]
            for lot in list(lots):
                if date.fromisoformat(lot["expiry"]) <= day:
                    qty = lot["qty"]
                    lots.remove(lot)
                    self._movement(state, movements, stamp, p.sku, lot["batch"], "EXPIRED", -qty,
                                   f"expiry-{day}-{p.sku}-{lot['batch']}")
            current = self._stock(state, p.sku)
            if first or current < int(p.target_stock * 0.45):
                qty = p.target_stock - current
                if qty > 0:
                    batch = f"{p.sku}-{day:%Y%m%d}-{'OPEN' if first else 'IN'}"
                    # Opening stock may already be partway through its shelf life.
                    life = max(1, int(p.shelf_life_days * 0.7)) if first else p.shelf_life_days
                    expiry = "9999-12-31" if p.shelf_life_days >= 3650 else (day + timedelta(days=life)).isoformat()
                    lots.append({"batch": batch, "qty": qty, "expiry": expiry})
                    self._movement(state, movements, stamp, p.sku, batch, "OPENING" if first else "REPLENISHMENT",
                                   qty, batch)
        state["opened_on"] = day.isoformat()

    def _return_due(self, state, stamp, transactions, items, movements):
        due, remaining = [], []
        for entry in state["pending_returns"]:
            (due if datetime.fromisoformat(entry["due"]) <= stamp else remaining).append(entry)
        state["pending_returns"] = remaining
        for entry in sorted(due, key=lambda x: x["due"]):
            sku, qty = entry["sku"], entry["qty"]
            product = self.by_sku[sku]
            receipt = "RET-" + entry["item_id"]
            total = entry["unit_paid"] * qty
            gross = entry["mrp"] * qty
            discount = gross - total
            transactions.append({
                "transaction_id": receipt, "store_id": self.store.store_id,
                "occurred_at": stamp.isoformat(), "transaction_type": "RETURN",
                "original_transaction_id": entry["transaction_id"], "customer_id": entry["customer_id"],
                "payment_method": entry["payment_method"], "line_count": 1, "unit_count": -qty,
                "gross_paise": -gross, "discount_paise": -discount, "net_paise": -total,
            })
            items.append({
                "item_id": receipt + "-1", "transaction_id": receipt, "sku": sku,
                "brand": product.brand, "product_name": product.name, "pack_size": product.pack_size,
                "unit": product.unit, "barcode": product.barcode,
                "batch_id": entry["batch"], "expiry_date": "" if entry["expiry"] == "9999-12-31" else entry["expiry"], "quantity": -qty,
                "mrp_paise": entry["mrp"], "shelf_price_paise": entry["shelf_price"],
                "unit_paid_paise": entry["unit_paid"], "discount_paise": -discount, "line_total_paise": -total,
            })
            if entry["sellable"] and date.fromisoformat(entry["expiry"]) > stamp.date():
                lots = state["lots"][sku]
                existing = next((lot for lot in lots if lot["batch"] == entry["batch"]), None)
                if existing:
                    existing["qty"] += qty
                else:
                    lots.append({"batch": entry["batch"], "qty": qty, "expiry": entry["expiry"]})
                self._movement(state, movements, stamp, sku, entry["batch"], "RETURN", qty, receipt)

    def _take_stock(self, state, sku, requested):
        lots = state["lots"][sku]
        lots.sort(key=lambda lot: (lot["expiry"], lot["batch"]))
        for lot in lots:
            qty = min(requested, lot["qty"])
            if qty:
                lot["qty"] -= qty
                requested -= qty
                yield lot["batch"], lot["expiry"], qty
            if not requested:
                break
        state["lots"][sku] = [lot for lot in lots if lot["qty"]]

    def simulate_hour(self, state: dict) -> dict[str, list[dict]]:
        self.validate_state(state)
        stamp = datetime.fromisoformat(state["next_hour"]).astimezone(IST)
        if stamp != self.next_open_hour(stamp):
            raise ValueError("State does not point to an open store hour")
        rng = random.Random(seed_for(self.seed, self.store.store_id, stamp.isoformat()))
        day_rng = random.Random(seed_for(self.seed, self.store.store_id, stamp.date(), "day"))
        transactions, items, movements = [], [], []
        if state["opened_on"] != stamp.date().isoformat():
            self._open_day(state, stamp, movements)
        self._return_due(state, stamp, transactions, items, movements)

        # Hourly traffic reflects opening, lunch and evening rushes.
        hours = list(range(self.store.opens, self.store.closes))
        curve = [0.55 + 0.7 * math.exp(-((h - 12.5) / 2.4) ** 2)
                 + 0.95 * math.exp(-((h - 18.5) / 2.5) ** 2) for h in hours]
        weekend = self.weekend_traffic_multiplier(stamp)
        # Recurring promotional days in the simulated store calendar.
        sale_event = (stamp.month, stamp.day) in {(1, 26), (8, 15), (10, 20), (11, 1), (12, 25)}
        season = 1.42 if sale_event else 1.0
        day_factor = day_rng.uniform(0.88, 1.12) * weekend * season
        mean = self.store.weekday_visitors * day_factor * curve[hours.index(stamp.hour)] / sum(curve)
        visitors = max(0, round(rng.gauss(mean, math.sqrt(mean))))
        conversion = self.store.conversion
        if 0 < conversion < 1:
            conversion = min(1.0, max(0.0, conversion + rng.uniform(-0.035, 0.035)))
        buyers = sum(rng.random() < conversion for _ in range(visitors))
        buyers = self.adjust_buyers(state, stamp, buyers)
        promo = self.promotions_for_hour(state, stamp, sale_event)
        pools = self._pools_for_day(stamp.date(), promo)

        sale_count = 0
        times = sorted(rng.randrange(3600) for _ in range(buyers))
        for seq, seconds in enumerate(times, 1):
            when = stamp + timedelta(seconds=seconds)
            receipt = f"{self.store.store_id}-{stamp:%Y%m%d%H}-{seq:06d}"
            customer = f"L{rng.randrange(1, 30001):05d}" if rng.random() < 0.52 else ""
            payment = rng.choices(["UPI", "Cash", "Debit Card", "Credit Card", "Wallet"],
                                  weights=[48, 25, 15, 10, 2])[0]
            desired_lines = rng.choices([1, 2, 3, 4, 5, 6, 7, 8, 9],
                                        weights=[9, 12, 16, 18, 16, 12, 8, 5, 4])[0]
            selected, receipt_items = set(), []
            anchor = ""
            for _ in range(desired_lines):
                pool, weights = pools[anchor]
                product = None
                for attempt in range(12):
                    candidate = rng.choices(pool, cum_weights=weights, k=1)[0]
                    if candidate.sku not in selected and self._stock(state, candidate.sku) > 0:
                        product = candidate
                        break
                if product is None:
                    break
                selected.add(product.sku)
                if not anchor:
                    anchor = product.department
                quantity = rng.choices([1, 2, 3], weights=[78, 18, 4])[0]
                allocations = self._take_stock(state, product.sku, quantity)
                pct = promo[product.sku]
                unit_paid = (product.price * (100 - pct) + 50) // 100
                for batch, expiry, qty in allocations:
                    item_id = f"{receipt}-{len(receipt_items) + 1:02d}"
                    discount = (product.mrp - unit_paid) * qty
                    line = {
                        "item_id": item_id, "transaction_id": receipt, "sku": product.sku,
                        "brand": product.brand, "product_name": product.name, "pack_size": product.pack_size,
                        "unit": product.unit, "barcode": product.barcode,
                        "batch_id": batch, "expiry_date": "" if expiry == "9999-12-31" else expiry, "quantity": qty,
                        "mrp_paise": product.mrp, "shelf_price_paise": product.price,
                        "unit_paid_paise": unit_paid, "discount_paise": discount,
                        "line_total_paise": unit_paid * qty,
                    }
                    receipt_items.append(line)
                    self._movement(state, movements, when, product.sku, batch, "SALE", -qty, item_id)
            if not receipt_items:
                continue
            sale_count += 1
            net = sum(x["line_total_paise"] for x in receipt_items)
            discount = sum(x["discount_paise"] for x in receipt_items)
            transactions.append({
                "transaction_id": receipt, "store_id": self.store.store_id, "occurred_at": when.isoformat(),
                "transaction_type": "SALE", "original_transaction_id": "", "customer_id": customer,
                "payment_method": payment, "line_count": len(receipt_items),
                "unit_count": sum(x["quantity"] for x in receipt_items),
                "gross_paise": net + discount, "discount_paise": discount, "net_paise": net,
            })
            items.extend(receipt_items)
            if rng.random() < 0.018:
                line = rng.choice(receipt_items)
                return_day = (stamp + timedelta(days=rng.randint(1, 7))).replace(
                    hour=rng.randrange(self.store.opens, self.store.closes))
                state["pending_returns"].append({
                    "due": return_day.isoformat(), "sku": line["sku"], "qty": 1,
                    "batch": line["batch_id"], "expiry": line["expiry_date"] or "9999-12-31",
                    "item_id": line["item_id"], "transaction_id": receipt, "customer_id": customer,
                    "payment_method": payment, "unit_paid": line["unit_paid_paise"],
                    "mrp": line["mrp_paise"], "shelf_price": line["shelf_price_paise"],
                    "sellable": rng.random() < 0.75,
                })

        traffic = [{
            "store_id": self.store.store_id, "hour_start": stamp.isoformat(),
            "visitors": visitors, "checkout_visitors": buyers, "completed_sales": sale_count,
            "sale_event": int(sale_event),
        }]
        state["next_hour"] = self.next_open_hour(stamp + timedelta(hours=1)).isoformat()
        return {"transactions": transactions, "transaction_items": items,
                "inventory_movements": movements, "hourly_traffic": traffic}
