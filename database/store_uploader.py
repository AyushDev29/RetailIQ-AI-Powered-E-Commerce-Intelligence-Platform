"""Persist complete store simulation hours and their checkpoint in PostgreSQL."""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path

from psycopg2.extras import Json, execute_values

from simulator.store_simulator import IST, ROOT, Store, StoreSimulator

SCHEMA = ROOT / "database" / "store_schema.sql"
TRANSACTION_COLUMNS = (
    "transaction_id", "store_id", "occurred_at", "transaction_type",
    "original_transaction_id", "customer_id", "payment_method", "line_count",
    "unit_count", "gross_paise", "discount_paise", "net_paise",
)
ITEM_COLUMNS = (
    "item_id", "transaction_id", "sku", "brand", "product_name", "pack_size",
    "unit", "barcode", "batch_id", "expiry_date", "quantity", "mrp_paise",
    "shelf_price_paise", "unit_paid_paise", "discount_paise", "line_total_paise",
)
MOVEMENT_COLUMNS = (
    "store_id", "movement_id", "occurred_at", "sku", "batch_id", "movement_type",
    "quantity_change", "stock_after", "reference_id",
)
TRAFFIC_COLUMNS = (
    "store_id", "hour_start", "visitors", "checkout_visitors", "completed_sales", "sale_event",
)
PRODUCT_COLUMNS = (
    "sku", "department", "category", "brand", "product_name", "pack_size", "unit",
    "brand_country", "market_presence", "country_of_manufacture", "barcode",
    "mrp_paise", "shelf_price_paise", "price_basis", "price_city", "price_retailer",
    "price_checked_on", "price_source_url", "shelf_life_days", "temperature_zone",
    "target_stock", "demand_weight",
)


def product_row(p):
    return {
        "sku": p.sku, "department": p.department, "category": p.category, "brand": p.brand,
        "product_name": p.name, "pack_size": p.pack_size, "unit": p.unit,
        "brand_country": p.brand_country, "market_presence": p.market_presence,
        "country_of_manufacture": p.manufacture_country, "barcode": p.barcode,
        "mrp_paise": p.mrp, "shelf_price_paise": p.price, "price_basis": p.price_basis,
        "price_city": p.price_city, "price_retailer": p.price_retailer,
        "price_checked_on": p.price_checked_on, "price_source_url": p.price_source_url,
        "shelf_life_days": p.shelf_life_days, "temperature_zone": p.zone,
        "target_stock": p.target_stock, "demand_weight": p.weight,
    }


def insert_rows(cursor, table, columns, rows, on_conflict=""):
    if not rows:
        return
    # Table and column names come exclusively from constants in this module.
    values = [tuple(None if row[col] == "" and col in {
        "original_transaction_id", "customer_id", "barcode", "expiry_date"
    } else row[col] for col in columns) for row in rows]
    statement = f"INSERT INTO retailiq.{table} ({', '.join(columns)}) VALUES %s {on_conflict}"
    execute_values(cursor, statement, values, page_size=1000)


def initialize(connection, simulator: StoreSimulator, start):
    print("Initializing database schema", flush=True)
    with connection:
        with connection.cursor() as cursor:
            cursor.execute(SCHEMA.read_text(encoding="utf-8"))
            if getattr(simulator, "company_enabled", False):
                cursor.execute((SCHEMA.parent / "company_schema.sql").read_text(encoding="utf-8"))
    print("Schema ready. Initializing store and catalog", flush=True)
    store = simulator.store
    initial = simulator.initial_state(start)
    with connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO retailiq.stores (store_id, city, profile) VALUES (%s, %s, %s) "
                "ON CONFLICT (store_id) DO NOTHING",
                (store.store_id, store.city, Json({**asdict(store), "seed": simulator.seed})),
            )
            cursor.execute(
                "INSERT INTO retailiq.simulator_state (store_id, state) VALUES (%s, %s) "
                "ON CONFLICT (store_id) DO NOTHING", (store.store_id, Json(initial)),
            )
            cursor.execute("SELECT state FROM retailiq.simulator_state WHERE store_id = %s FOR UPDATE",
                           (store.store_id,))
            simulator.validate_state(cursor.fetchone()[0])
            print("Store state ready. Loading product catalog", flush=True)
            products = [product_row(p) for p in simulator.products]
            insert_rows(cursor, "products", PRODUCT_COLUMNS, products, "ON CONFLICT (sku) DO NOTHING")
            cursor.execute(f"SELECT {', '.join(PRODUCT_COLUMNS)} FROM retailiq.products WHERE sku = ANY(%s)",
                           ([p["sku"] for p in products],))
            stored = {row[0]: row for row in cursor.fetchall()}
            for product in products:
                expected = tuple(None if col == "barcode" and product[col] == "" else product[col]
                                 for col in PRODUCT_COLUMNS)
                if stored.get(product["sku"]) != expected:
                    raise ValueError(f"Catalog differs from stored SKU {product['sku']}. Migrate the catalog first.")
    print("Database initialization complete", flush=True)


def ingest_next_hour(connection, simulator: StoreSimulator, cutoff: datetime) -> bool:
    """Commit one complete hour and its new checkpoint together."""
    store_id = simulator.store.store_id
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT state FROM retailiq.simulator_state WHERE store_id = %s FOR UPDATE",
                           (store_id,))
            result = cursor.fetchone()
            if result is None:
                raise RuntimeError("Store state was not initialized")
            state = result[0]
            simulator.validate_state(state)
            if "company" in state and not getattr(simulator, "company_enabled", False):
                raise ValueError("This store uses company simulation. Continue with --company.")
            stamp = datetime.fromisoformat(state["next_hour"])
            if stamp + timedelta(hours=1) > cutoff:
                return False
            rows = simulator.simulate_hour(state)
            insert_rows(cursor, "transactions", TRANSACTION_COLUMNS, rows["transactions"])
            insert_rows(cursor, "transaction_items", ITEM_COLUMNS, rows["transaction_items"])
            insert_rows(cursor, "inventory_movements", MOVEMENT_COLUMNS, rows["inventory_movements"])
            insert_rows(cursor, "hourly_traffic", TRAFFIC_COLUMNS, rows["hourly_traffic"])
            if getattr(simulator, "company_enabled", False):
                persist_company_hour(cursor, store_id, stamp, simulator.last_report)
            cursor.execute(
                "INSERT INTO retailiq.ingested_windows (store_id, hour_start, row_counts) VALUES (%s, %s, %s)",
                (store_id, stamp, Json({key: len(value) for key, value in rows.items()})),
            )
            cursor.execute(
                "UPDATE retailiq.simulator_state SET state = %s, updated_at = now() WHERE store_id = %s",
                (Json(state), store_id),
            )
    return True


def persist_company_hour(cursor, store_id, stamp, report):
    """Save decisions in the same transaction as POS rows and the checkpoint."""
    cursor.execute(
        "INSERT INTO retailiq.company_hourly (store_id, hour_start, summary) VALUES (%s, %s, %s)",
        (store_id, stamp, Json(report["summary"])),
    )
    if report["events"]:
        execute_values(cursor,
            "INSERT INTO retailiq.company_events "
            "(event_id, store_id, hour_start, department, kind, title, details) VALUES %s",
            [(e["event_id"], store_id, stamp, e["department"], e["kind"], e["title"],
              Json(e["details"])) for e in report["events"]], page_size=500,
        )
    if report["orders"]:
        execute_values(cursor,
            "INSERT INTO retailiq.company_orders "
            "(order_id, store_id, sku, quantity, unit_cost_paise, total_paise, placed_at, due_at, status, supplier_id, supplier_name) "
            "VALUES %s ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status",
            [(o["order_id"], store_id, o["sku"], o["quantity"], o["unit_cost_paise"], o["total_paise"],
              o["placed"], o["due"], o["status"], o["supplier_id"], o["supplier_name"])
             for o in report["orders"]], page_size=500,
        )
