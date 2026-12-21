# RetailIQ

The physical store simulator generates sales, inventory movements and traffic. The GitHub Actions workflow sends completed hours to Supabase PostgreSQL.

Read [STORE_SIMULATOR.md](STORE_SIMULATOR.md) for local generation and validation. Read [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for the Supabase connection and scheduled workflow setup.

The older `insert_to_db.py` generates e-commerce data. The store pipeline uses `run_store_pipeline.py`.
