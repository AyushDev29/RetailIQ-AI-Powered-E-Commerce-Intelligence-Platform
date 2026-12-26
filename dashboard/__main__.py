"""Run the local RetailIQ dashboard."""
import argparse
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .data import json_value, read_dashboard

WEB = Path(__file__).resolve().parent / "web"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--demo", action="store_true", help="Use clearly labeled sample data")
    modes.add_argument("--company-demo", action="store_true", help="Preview simulated company decisions offline")
    args = parser.parse_args()

    if not (args.demo or args.company_demo):
        from dotenv import load_dotenv
        load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=False)

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *handler_args, **kwargs):
            super().__init__(*handler_args, directory=str(WEB), **kwargs)

        def do_GET(self):
            url = urlsplit(self.path)
            if url.path != "/api/dashboard":
                return super().do_GET()
            query = parse_qs(url.query)
            period = query.get("period", ["day"])[0]
            store = query.get("store", [""])[0] or None
            if period not in ("day", "week", "all"):
                return self.send_json(400, {"error": "Choose a valid date range."})
            try:
                if args.company_demo:
                    from .company_demo import company_demo_dashboard
                    data = company_demo_dashboard(store, period)
                elif args.demo:
                    from .demo import demo_dashboard
                    data = demo_dashboard(store, period)
                else:
                    import psycopg2
                    dsn = os.getenv("SUPABASE_DB_URL", "").strip()
                    if not dsn:
                        return self.send_json(503, {"error": "SUPABASE_DB_URL is missing from the project .env file."})
                    connection = psycopg2.connect(dsn, connect_timeout=20, sslmode="require",
                                                  application_name="retailiq_dashboard")
                    try:
                        data = read_dashboard(connection, store, period)
                    finally:
                        connection.close()
                self.send_json(200, data)
            except ValueError:
                self.send_json(400, {"error": "The selected store is unavailable."})
            except Exception as exc:
                print(f"Dashboard data request failed ({type(exc).__name__}).", flush=True)
                self.send_json(503, {"error": "Could not read the retail data. Check the local database connection and try again."})

        def send_json(self, status, data):
            body = json.dumps(data, default=json_value).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *values):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"RetailIQ dashboard: http://127.0.0.1:{args.port} "
          f"({'sample data' if args.demo or args.company_demo else 'Supabase'})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
