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


def read_dashboard(connection, store=None, period="day", view="overview", sales_page=0, transaction_kind="ALL"):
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
                           coalesce(sum(t.gross_paise) FILTER (WHERE t.transaction_type = 'SALE'), 0) / 100.0 AS gross_sales,
                           coalesce(sum(t.discount_paise) FILTER (WHERE t.transaction_type = 'SALE'), 0) / 100.0 AS discounts,
                           -coalesce(sum(t.net_paise) FILTER (WHERE t.transaction_type = 'RETURN'), 0) / 100.0 AS return_amount,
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
            granularity = "hour" if period == "day" else "month" if period == "all" else "day"
            series = rows(f"""
                SELECT date_trunc('{granularity}', t.occurred_at AT TIME ZONE 'Asia/Kolkata') AS label,
                       sum(t.net_paise) / 100.0 AS revenue,
                       count(*) FILTER (WHERE t.transaction_type = 'SALE') AS sales
                FROM retailiq.transactions t WHERE {tx_filter}
                GROUP BY 1 ORDER BY 1
            """, params)
            result.update(metrics=totals, previous=previous, series=series)

            if view == "sales":
                result["branch_revenue"] = rows(f"""
                    SELECT s.store_id, s.city, coalesce(sum(t.net_paise), 0) / 100.0 AS revenue
                    FROM retailiq.transactions t
                    JOIN retailiq.stores s ON s.store_id = t.store_id
                    WHERE {tx_filter}
                    GROUP BY s.store_id, s.city
                    ORDER BY revenue DESC, s.store_id
                """, params)
                result["top_revenue_branch"] = result["branch_revenue"][0] if result["branch_revenue"] else None
                result["peak_hours"] = rows(f"""
                    WITH hours AS (SELECT generate_series(0, 23) AS hour), sales AS (
                        SELECT extract(hour FROM (t.occurred_at AT TIME ZONE 'Asia/Kolkata'))::int AS hour,
                               coalesce(sum(t.net_paise), 0) / 100.0 AS revenue,
                               count(*) FILTER (WHERE t.transaction_type = 'SALE') AS purchases
                        FROM retailiq.transactions t WHERE {tx_filter}
                        GROUP BY 1
                    )
                    SELECT hours.hour, coalesce(sales.revenue, 0) AS revenue,
                           coalesce(sales.purchases, 0) AS purchases
                    FROM hours LEFT JOIN sales USING (hour)
                    ORDER BY hours.hour
                """, params)
                result["company_result"] = None
                if company_ready:
                    company_result = rows("""
                        SELECT count(*) AS branches,
                               coalesce(sum(coalesce((latest.summary->>'revenue_paise')::numeric, 0)), 0) / 100.0 AS revenue,
                               coalesce(sum(coalesce((latest.summary->>'cogs_paise')::numeric, 0)), 0) / 100.0 AS cogs,
                               coalesce(sum(coalesce((latest.summary->>'wages_paise')::numeric, 0)), 0) / 100.0 AS wages,
                               coalesce(sum(coalesce((latest.summary->>'waste_paise')::numeric, 0)), 0) / 100.0 AS waste,
                               coalesce(sum(coalesce((latest.summary->>'operating_result_paise')::numeric, 0)), 0) / 100.0 AS result
                        FROM (
                            SELECT DISTINCT ON (store_id) store_id, summary
                            FROM retailiq.company_hourly
                            WHERE store_id = ANY(%(scope_stores)s)
                              AND (%(store)s::text IS NULL OR store_id = %(store)s)
                            ORDER BY store_id, hour_start DESC
                        ) AS latest
                    """, {"store": store, "scope_stores": scope_stores})[0]
                    if company_result["branches"]:
                        result["company_result"] = company_result

            if view == "overview":
                result["branch_performance"] = rows(f"""
                    WITH sales AS (
                        SELECT t.store_id,
                               coalesce(sum(t.net_paise), 0) / 100.0 AS revenue,
                               count(*) FILTER (WHERE t.transaction_type = 'SALE') AS purchases,
                               count(*) FILTER (WHERE t.transaction_type = 'RETURN') AS returns
                        FROM retailiq.transactions t WHERE {tx_filter}
                        GROUP BY t.store_id
                    ), traffic AS (
                        SELECT v.store_id, coalesce(sum(v.visitors), 0) AS visitors
                        FROM retailiq.hourly_traffic v WHERE {visitor_filter}
                        GROUP BY v.store_id
                    )
                    SELECT s.store_id, s.city,
                           coalesce(sales.revenue, 0) AS revenue,
                           coalesce(sales.purchases, 0) AS purchases,
                           coalesce(sales.returns, 0) AS returns,
                           coalesce(traffic.visitors, 0) AS visitors
                    FROM retailiq.stores s
                    LEFT JOIN sales ON sales.store_id = s.store_id
                    LEFT JOIN traffic ON traffic.store_id = s.store_id
                    WHERE s.store_id = ANY(%(scope_stores)s)
                      AND (%(store)s::text IS NULL OR s.store_id = %(store)s)
                    ORDER BY revenue DESC, s.store_id
                """, params)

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
            if view == "sales":
                result["top_products"] = sorted(
                    product_rows,
                    key=lambda item: (int(item["units"]), float(item["revenue"])),
                    reverse=True,
                )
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
                page_size = 25
                page = max(0, int(sales_page))
                transaction_params = {**params, "page_size": page_size, "page_offset": page * page_size,
                                      "transaction_kind": transaction_kind}
                tx_scope = tx_filter + " AND (%(transaction_kind)s = 'ALL' OR t.transaction_type = %(transaction_kind)s)"
                result["transactions"] = rows(f"""
                    SELECT t.transaction_id, t.store_id, t.occurred_at, t.transaction_type,
                           t.original_transaction_id, t.payment_method, t.line_count, t.unit_count,
                           t.gross_paise, t.discount_paise, t.net_paise,
                           coalesce((
                               SELECT jsonb_agg(jsonb_build_object(
                                   'sku', i.sku, 'product_name', i.product_name,
                                   'brand', i.brand, 'quantity', i.quantity,
                                   'unit_paid_paise', i.unit_paid_paise,
                                   'discount_paise', i.discount_paise,
                                   'line_total_paise', i.line_total_paise,
                                   'batch_id', i.batch_id, 'expiry_date', i.expiry_date
                               ) ORDER BY i.item_id)
                               FROM retailiq.transaction_items i WHERE i.transaction_id = t.transaction_id
                           ), '[]'::jsonb) AS items
                    FROM retailiq.transactions t WHERE {tx_scope}
                    ORDER BY t.occurred_at DESC, t.transaction_id DESC
                    LIMIT %(page_size)s OFFSET %(page_offset)s
                """, transaction_params)
                result["transaction_page"] = page
                result["transaction_page_size"] = page_size
                result["transaction_kind"] = transaction_kind
                result["transaction_total"] = rows(f"""
                    SELECT count(*) AS total FROM retailiq.transactions t WHERE {tx_scope}
                """, transaction_params)[0]["total"]

        if view in ("overview", "inventory"):
            result["inventory"] = rows("""
                WITH balances AS (
                    SELECT store_id, sku, sum(quantity_change) AS stock
                    FROM retailiq.inventory_movements
                    WHERE store_id = ANY(%(scope_stores)s)
                      AND (%(store)s::text IS NULL OR store_id = %(store)s)
                      AND occurred_at < %(end)s
                    GROUP BY store_id, sku
                ), movements AS (
                    SELECT store_id, sku, sum(quantity_change) AS period_change
                    FROM retailiq.inventory_movements
                    WHERE store_id = ANY(%(scope_stores)s)
                      AND (%(store)s::text IS NULL OR store_id = %(store)s)
                      AND (%(start)s::timestamptz IS NULL OR occurred_at >= %(start)s)
                      AND occurred_at < %(end)s
                    GROUP BY store_id, sku
                )
                SELECT l.store_id, p.sku, p.product_name AS name, p.brand, p.department,
                       l.stock, p.target_stock AS target,
                       coalesce(m.period_change, 0) AS period_change
                FROM balances l JOIN retailiq.products p ON p.sku = l.sku
                LEFT JOIN movements m ON m.store_id = l.store_id AND m.sku = l.sku
                ORDER BY (l.stock::numeric / greatest(p.target_stock, 1)), p.product_name, l.store_id
            """, params)
            result["order_tracking_available"] = company_ready
            result["orders"] = []
            result["incoming_units"] = 0
            if company_ready:
                result["incoming_units"] = rows("""
                    SELECT coalesce(sum(quantity), 0) AS units
                    FROM retailiq.company_orders
                    WHERE store_id = ANY(%(scope_stores)s)
                      AND (%(store)s::text IS NULL OR store_id = %(store)s)
                      AND status = 'APPROVED'
                """, {"store": store, "scope_stores": scope_stores})[0]["units"]
                result["orders"] = rows("""
                    SELECT DISTINCT ON (o.store_id, o.sku)
                           o.store_id, o.sku, o.order_id, o.quantity, o.due_at, o.status,
                           o.placed_at, o.supplier_name
                    FROM retailiq.company_orders o
                    WHERE o.store_id = ANY(%(scope_stores)s)
                      AND (%(store)s::text IS NULL OR o.store_id = %(store)s)
                    ORDER BY o.store_id, o.sku, (o.status = 'APPROVED') DESC, o.placed_at DESC, o.order_id DESC
                """, {"store": store, "scope_stores": scope_stores})

        if view == "company":
            company = {"snapshots": [], "events": [], "orders": []}
            if company_ready:
                company["snapshots"] = rows("""
                    SELECT DISTINCT ON (store_id) store_id, hour_start, summary
                    FROM retailiq.company_hourly
                    WHERE (%(store)s::text IS NULL OR store_id = %(store)s)
                      AND (%(start)s::timestamptz IS NULL OR hour_start >= %(start)s)
                      AND hour_start < %(end)s
                    ORDER BY store_id, hour_start DESC
                """, params)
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
                          AND (%(start)s::timestamptz IS NULL OR o.placed_at >= %(start)s)
                          AND o.placed_at < %(end)s
                        ORDER BY o.placed_at DESC, o.order_id DESC LIMIT 50
                    """, params)
            result["company"] = company

        return result
