"""Run company branches locally without writing to a database."""
import argparse
from collections import Counter
from datetime import datetime
import json

from simulator.company import CompanySimulator
from simulator.store_profiles import COMPANY_STORES, DEFAULT_COMPANY_STORES
from simulator.store_simulator import IST, load_catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stores", default=",".join(DEFAULT_COMPANY_STORES))
    parser.add_argument("--hours", type=int, default=24, help="Simulated open hours per branch")
    parser.add_argument("--start", default=None, help="Opening date YYYY-MM-DD")
    parser.add_argument("--ollama-model", default=None, help="Optional local manager model")
    parser.add_argument("--events", help="Optional JSONL output file for department decisions")
    args = parser.parse_args()
    ids = [s.strip() for s in args.stores.split(",")]
    if not ids or len(set(ids)) != len(ids) or any(s not in COMPANY_STORES for s in ids):
        parser.error("Choose unique branches from " + ", ".join(COMPANY_STORES))
    if not 1 <= args.hours <= 1000:
        parser.error("--hours must be between 1 and 1000")
    if args.ollama_model and "cloud" in args.ollama_model.lower():
        parser.error("Choose a locally installed model")
    try:
        day = datetime.strptime(args.start, "%Y-%m-%d").date() if args.start else datetime.now(IST).date()
    except ValueError:
        parser.error("--start must use YYYY-MM-DD")
    catalog = load_catalog()
    output = open(args.events, "x", encoding="utf-8") if args.events else None
    try:
        for branch in ids:
            store = COMPANY_STORES[branch]
            sim = CompanySimulator(catalog, store, model=args.ollama_model)
            start = datetime.combine(day, datetime.min.time(), IST).replace(hour=store.opens)
            state = sim.initial_state(start)
            counts, generated = Counter(), Counter()
            for _ in range(args.hours):
                rows = sim.simulate_hour(state)
                generated.update({name: len(values) for name, values in rows.items()})
                for event in sim.last_report["events"]:
                    counts[event["department"]] += 1
                    if output:
                        output.write(json.dumps({"store_id": branch, "hour": sim.last_report["hour"],
                                                 **event}) + "\n")
            print(json.dumps({"store": branch, "hours": args.hours, "generated_rows": dict(generated),
                              "decisions": dict(counts),
                              "latest_summary": sim.last_report["summary"]}, indent=2))
    finally:
        if output:
            output.close()


if __name__ == "__main__":
    main()
