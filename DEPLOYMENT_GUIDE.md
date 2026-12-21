# Supabase and GitHub Actions

The store workflow creates the `retailiq` PostgreSQL schema and writes simulated store data there. Existing e-commerce tables are left in place.

## Configure the connection

1. In the new Supabase project, open **Connect** and select **Session pooler**. GitHub-hosted runners generally need the IPv4-compatible pooler.
2. Copy the complete connection string with the database password filled in. Keep it private.
3. In the GitHub repository, open **Settings → Secrets and variables → Actions** and create the repository secret `SUPABASE_DB_URL` with that string.
4. Open **Actions → RetailIQ Store Simulation → Run workflow** for the first run. An optional `start_date` in YYYY-MM-DD format starts a backfill when no checkpoint exists. The default starts at today's store opening.

The workflow runs at 10:00 through 22:00 India time each day, after each completed store hour. GitHub may delay scheduled runs. Each invocation processes up to 48 completed hours, so interrupted runs can catch up. Use the manual `max_hours` input to change the limit for a backfill.

## Data and restart behavior

The tables are `retailiq.stores`, `products`, `transactions`, `transaction_items`, `inventory_movements`, `hourly_traffic`, `simulator_state` and `ingested_windows`. Each hour and its checkpoint are committed together. The next run resumes from the checkpoint.

A changed catalog, seed or store configuration requires a deliberate state migration or a new store ID. The pipeline stops on a mismatch to avoid mixing incompatible histories.

## Local run

Install `requirements-store.txt` and set `SUPABASE_DB_URL` in the process environment or local `.env` before running `python run_store_pipeline.py`. Environment variables take precedence. The local `simulate_store.py` command continues to generate files only.

[Supabase connection methods](https://supabase.com/docs/guides/database/connecting-to-postgres) and [GitHub schedule behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule) describe connection and scheduling details.
