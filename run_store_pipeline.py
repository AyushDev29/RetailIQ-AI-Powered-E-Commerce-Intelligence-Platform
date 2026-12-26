"""Generate completed store hours and commit them to Supabase PostgreSQL."""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date, datetime

from simulator.store_simulator import IST, ROOT, Store, StoreSimulator, load_catalog


def database_failure_reason(exc):
    """Return a fixed diagnostic label without printing connection details."""
    message = str(exc).lower()
    reasons = (
        (("can't adapt type",), "a generated value could not be converted for PostgreSQL"),
        (("no results to fetch",), "a query returned no result to fetch"),
        (("not all arguments converted", "tuple index out of range", "placeholders but"), "query parameters did not match the SQL placeholders"),
        (("can't execute an empty query",), "an empty query was submitted"),
        (("syntax error",), "PostgreSQL reported a SQL syntax error"),
        (("permission denied",), "PostgreSQL denied an operation"),
        (("could not translate host name", "name or service not known", "getaddrinfo failed"), "host name resolution failed"),
        (("timeout expired", "timed out", "connection timeout"), "connection timed out"),
        (("connection refused",), "connection refused"),
        (("password authentication failed", "authentication failed"), "database authentication failed"),
        (("does not exist",), "database or database object does not exist"),
        (("ssl", "tls", "certificate"), "encrypted connection failed"),
        (("network is unreachable", "no route to host"), "database network route unavailable"),
    )
    for patterns, reason in reasons:
        if any(pattern in message for pattern in patterns):
            return reason
    return "unclassified database error"


def main():
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=False)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-date", default=os.getenv("RETAILIQ_START_DATE") or None,
                        help="Initial date in YYYY-MM-DD format. Used only when no checkpoint exists.")
    parser.add_argument("--max-hours", type=int, default=os.getenv("RETAILIQ_MAX_HOURS") or "48",
                        help="Maximum completed hours to process in this run")
    parser.add_argument("--store-id", default=None)
    parser.add_argument("--company", action="store_true", help="Enable department decisions")
    parser.add_argument("--stores", help="Comma-separated company branch IDs")
    parser.add_argument("--ollama-model", help="Optional locally installed Ollama manager model")
    args = parser.parse_args()
    from simulator.store_profiles import COMPANY_STORES, DEFAULT_COMPANY_STORES
    if args.stores and (not args.company or args.store_id):
        parser.error("--stores requires --company and cannot be combined with --store-id")
    if args.ollama_model and (not args.company or "cloud" in args.ollama_model.lower()):
        parser.error("--ollama-model requires --company and a local model")
    if args.company:
        ids = args.stores.split(",") if args.stores else ([args.store_id] if args.store_id else DEFAULT_COMPANY_STORES)
        ids = [s.strip() for s in ids]
        if not ids or len(set(ids)) != len(ids) or any(s not in COMPANY_STORES for s in ids):
            parser.error("Choose unique company branch IDs: " + ", ".join(COMPANY_STORES))
        stores = [COMPANY_STORES[s] for s in ids]
    else:
        stores = [Store(store_id=args.store_id or "MUM001")]
    if not 1 <= args.max_hours <= 1000:
        parser.error("--max-hours must be between 1 and 1000")
    try:
        start_day = date.fromisoformat(args.start_date) if args.start_date else datetime.now(IST).date()
    except ValueError:
        parser.error("--start-date must use YYYY-MM-DD")
    dsn = os.getenv("SUPABASE_DB_URL", "").strip()
    if not dsn or "[YOUR" in dsn.upper():
        parser.error("Set SUPABASE_DB_URL to the new project's complete connection string")

    import psycopg2
    from database.store_uploader import initialize, ingest_next_hour

    catalog = load_catalog()
    cutoff = datetime.now(IST)
    stage = "connect"
    try:
        connection = psycopg2.connect(dsn, connect_timeout=20, sslmode="require",
                                      application_name="retailiq_store_pipeline")
        for store in stores:
            if args.company:
                from simulator.company import CompanySimulator
                simulator = CompanySimulator(catalog, store, model=args.ollama_model)
            else:
                simulator = StoreSimulator(catalog, store)
            start = datetime.combine(start_day, datetime.min.time(), tzinfo=IST).replace(hour=store.opens)
            stage = "initialize"
            initialize(connection, simulator, start)
            stage = "ingest"
            hours = 0
            while hours < args.max_hours and ingest_next_hour(connection, simulator, cutoff):
                hours += 1
                print(f"Committed {store.store_id} hour {hours}", flush=True)
            print(f"Completed. Committed {hours} hour(s) for {store.store_id}.")
    except psycopg2.Error as exc:
        code = f" (PostgreSQL code {exc.pgcode})" if exc.pgcode else ""
        print(f"Database operation failed during {stage}{code}. Reason: {database_failure_reason(exc)}. "
              f"Error type: {type(exc).__name__}.",
              file=sys.stderr)
        return 1
    except (ValueError, RuntimeError) as exc:
        print(f"Pipeline stopped: {exc}", file=sys.stderr)
        return 1
    finally:
        if "connection" in locals():
            connection.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
