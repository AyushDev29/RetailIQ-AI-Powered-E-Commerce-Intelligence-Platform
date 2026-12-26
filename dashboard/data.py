"""Read only the data needed by the active RetailIQ dashboard page."""
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal

IST = timezone(timedelta(hours=5, minutes=30))
VALID_VIEWS = {"overview", "sales", "inventory", "company", "ai"}


def json_value(value):
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"Unsupported value type: {type(value).__name__}")


def read_dashboard(connection, store=None, period="day", view="overview"):
    """Build one page's payload so requests don't fetch unused dashboard data."""
    if period not in ("day", "week", "all") or view not in VALID_VIEWS:
        raise ValueError("Choose a valid dashboard view and date range")

    from psycopg2.extras import RealDictCursor

    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        def rows(sql, params=None):
            cursor.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]

        company_ready = rows(
            "SELECT to_regclass('retailiq.company_hourly') IS NOT NULL AS ready"
        )[0]["ready"]
        if company_ready:
            stores = rows("""
                SELECT s.store_id, s.city
                FROM retailiq.stores s
                WHERE EXISTS (
                    SELECT 1 FROM retailiq.company_hourly c WHERE c.store_id = s.store_id
                )
                ORDER BY s.store_id
            """)
        else:
            stores = rows("SELECT store_id, city FROM retailiq.stores ORDER BY store_id")
        if not stores and company_ready:
            stores = rows("SELECT store_id, city FROM retailiq.stores ORDER BY store_id")
        if store and store not in {s["store_id"] for s in stores}:
            raise ValueError("Unknown store")

        scope_stores = [s["store_id"] for s in stores]
        latest = rows("""
            SELECT max(hour_start) AS latest_hour, max(ingested_at) AS updated
            FROM retailiq.ingested_windows
            WHERE store_id = ANY(%(scope_stores)s)
              AND (%(store)s::text IS NULL OR store_id = %(store)s)
        """, {"store": store, "scope_stores": scope_stores})[0]
        anchor = (latest["latest_hour"] or datetime.now(IST)).astimezone(IST).date()
        end = datetime.combine(anchor + timedelta(days=1), time.min, IST)
        start = None if period == "all" else end - timedelta(days=7 if period == "week" else 1)
        params = {"store": store, "scope_stores": scope_stores, "start": start, "end": end}
        result = {
            "mode": "live", "stores": stores, "period": period,
            "anchor": anchor.isoformat(), "updated": latest["updated"],
        }

        if view in ("overview", "sales"):
            tx_filter = """
                t.store_id = ANY(%(scope_stores)s)
                AND (%(store)s::text IS NULL OR t.store_id = %(store)s)
                AND (%(start)s::timestamptz IS NULL OR t.occurred_at >= %(start)s)
                AND t.occurred_at < %(end)s
            """
            visitor_filter = """
                v.store_id = ANY(%(scope_stores)s)
                AND (%(store)s::text IS NULL OR v.store_id = %(store)s)
                AND (%(start)s::timestamptz IS NULL OR v.hour_start >= %(start)s)
                AND v.hour_start < %(end)s
            """

            def metrics(p):
                totals = rows(f"""
                    SELECT coalesce(sum(t.net_paise), 0) / 100.0 AS revenue,
                           count(*) FILTER (WHERE t.transaction_type = 'SALE') AS sales,
                           count(*) FILTER (WHERE t.transaction_type = 'RETURN') AS returns,
                           coalesce(sum(t.unit_count), 0) AS units,
                           (SELECT coalesce(sum(v.visitors), 0)
                            FROM retailiq.hourly_traffic v WHERE {visitor_filter}) AS visitors
                    FROM retailiq.transactions t WHERE {tx_filter}
                """, p)[0]
                totals["average_bill"] = float(totals["revenue"]) / totals["sales"] if totals["sales"] else 0
                return totals

            totals = metrics(params)
            previous = None
            if start:
                previous = metrics({**params, "start": start - (end - start), "end": start})
            granularity = "hour" if period == "day" else "day"
            series = rows(f"""
                SELECT date_trunc('{granularity}', t.occurred_at AT TIME ZONE 'Asia/Kolkata') AS label,
                       sum(t.net_paise) / 100.0 AS revenue,
                       count(*) FILTER (WHERE t.transaction_type = 'SALE') AS sales
                FROM retailiq.transactions t WHERE {tx_filter}
                GROUP BY 1 ORDER BY 1
            """, params)
            result.update(metrics=totals, previous=previous, series=series)

            product_rows = rows(f"""
                SELECT i.sku, i.product_name AS name, i.brand, p.department,
                       sum(i.quantity) AS units, sum(i.line_total_paise) / 100.0 AS revenue
                FROM retailiq.transaction_items i
                JOIN retailiq.transactions t ON t.transaction_id = i.transaction_id
                JOIN retailiq.products p ON p.sku = i.sku
                WHERE {tx_filter}
                GROUP BY i.sku, i.product_name, i.brand, p.department
            """, params)
            department_totals = {}
            for product in product_rows:
                department_totals[product["department"]] = (
                    department_totals.get(product["department"], 0) + float(product["revenue"])
                )
            product_rows.sort(key=lambda item: float(item["revenue"]), reverse=True)
            result["products"] = product_rows[:12]
            if view in ("overview", "sales"):
                result["departments"] = sorted(
                    ({"name": name, "revenue": revenue} for name, revenue in department_totals.items()),
                    key=lambda item: item["revenue"], reverse=True,
                )

            if view == "sales":
                result["payments"] = rows(f"""
                    SELECT t.payment_method AS name, count(*) AS sales
                    FROM retailiq.transactions t
                    WHERE {tx_filter} AND t.transaction_type = 'SALE'
                    GROUP BY t.payment_method ORDER BY sales DESC
                """, params)

        if view in ("overview", "inventory"):
            result["inventory"] = rows("""
                WITH balances AS (
                    SELECT store_id, sku, sum(quantity_change) AS stock
                    FROM retailiq.inventory_movements
                    WHERE store_id = ANY(%(scope_stores)s)
                      AND (%(store)s::text IS NULL OR store_id = %(store)s)
                    GROUP BY store_id, sku
                )
                SELECT p.sku, p.product_name AS name, p.brand, p.department,
                       sum(l.stock) AS stock, p.target_stock * count(*) AS target
                FROM balances l JOIN retailiq.products p ON p.sku = l.sku
                GROUP BY p.sku, p.product_name, p.brand, p.department, p.target_stock
                ORDER BY (sum(l.stock)::numeric / greatest(p.target_stock * count(*), 1)), p.product_name
            """, {"store": store, "scope_stores": scope_stores})

        if view == "company":
            company = {"snapshots": [], "events": [], "orders": []}
            if company_ready:
                company["snapshots"] = rows("""
                    SELECT DISTINCT ON (store_id) store_id, hour_start, summary
                    FROM retailiq.company_hourly
                    WHERE (%(store)s::text IS NULL OR store_id = %(store)s)
                    ORDER BY store_id, hour_start DESC
                """, {"store": store})
                if company["snapshots"]:
                    company["events"] = rows("""
                        SELECT event_id, store_id, hour_start, department, kind, title, details
                        FROM retailiq.company_events
                        WHERE (%(store)s::text IS NULL OR store_id = %(store)s)
                          AND (%(start)s::timestamptz IS NULL OR hour_start >= %(start)s)
                          AND hour_start < %(end)s
                        ORDER BY hour_start DESC, event_id DESC LIMIT 100
                    """, params)
                    company["orders"] = rows("""
                        SELECT o.*, p.product_name FROM retailiq.company_orders o
                        JOIN retailiq.products p ON p.sku = o.sku
                        WHERE (%(store)s::text IS NULL OR o.store_id = %(store)s)
                        ORDER BY o.placed_at DESC, o.order_id DESC LIMIT 50
                    """, {"store": store})
            result["company"] = company

        return result
