# RetailIQ company simulation

The original MUM001 simulator remains available. The company simulation uses separate
branch IDs and the same POS tables, with additive company tables.

Company branches use a long-tail product demand curve, distinct provisional
department mixes, and branch-specific weekend traffic. This creates slower
products and different branch sales mixes while keeping retries reproducible for
the same hour. City differences are clearly labeled simulation assumptions, not
measured local customer preferences; they should be replaced with local evidence
when available. The original MUM001 simulator keeps its former demand behavior.

## What the workers do

| Department | Simulated decisions |
| --- | --- |
| Management | Chooses a daily operating policy for purchasing, pricing and staffing. |
| Inventory | Checks stock and incoming quantities against recent sales and reorder points. |
| Purchasing | Creates orders with a supplier, quantity, estimated cost and arrival time. |
| Finance | Approves orders within a daily budget and cash reserve, and tracks estimated revenue, costs, wages and waste. |
| Logistics | Receives approved orders after their delivery time and adds stock to the store. |
| Pricing | Offers bounded discounts on slow stock. Later baskets use those offers. |
| HR | Plans shifts and wages. Cashier capacity limits the number of shoppers served. |

The existing POS engine still handles baskets, returns, expiry and stock movements.
Wholesale costs, wages, suppliers and lead times are simulation assumptions.
Interbranch transfers and full payroll are not implemented yet.

## Try locally without a database

Run from the project folder.

~~~powershell
python -m dashboard --company-demo --port 8001
~~~

Open http://127.0.0.1:8001 and select **Company agents**. The preview generates
sample data in memory from the company simulator. The first load can take a few
seconds. It does not write to Supabase.

~~~powershell
python simulate_company.py --hours 13 --stores MUM101,DEL101,BLR101
~~~

Add `--events company-events.jsonl` to write a new decision log file. The command
refuses to overwrite an existing file. This offline command does not change Supabase.

## Optional local model

The manager uses rules by default. With a locally installed Ollama model it can
choose among bounded daily policies. Finance and stock constraints still apply.
An unavailable or invalid model response falls back to rules and records that source.

After installing [Ollama](https://ollama.com/download), an example local model is
[Qwen 2.5 3B](https://ollama.com/library/qwen2.5:3b).

~~~powershell
ollama pull qwen2.5:3b
python simulate_company.py --stores MUM101 --hours 1 --ollama-model qwen2.5:3b
~~~

The model must be running locally. The hosted GitHub runner uses rules, since it
cannot reach an Ollama instance on your PC.

## Store company results

With the existing local database connection available, run

~~~powershell
python run_store_pipeline.py --company --stores MUM101,DEL101,BLR101 --max-hours 2
python -m dashboard
~~~

Open the dashboard and select **Company agents**. The first command creates the
additional tables and writes up to two completed hours per branch. It does not
replace MUM001. For a local model, add `--ollama-model qwen2.5:3b` to the runner.
Each branch resumes from its stored checkpoint. POS rows, orders, decisions and
the checkpoint are committed together for each hour.

## Automation and storage

The `company_simulator.yml` workflow runs once daily at **7:17 AM India time**
for `MUM101`, `DEL101` and `BLR101`. Each branch has its own state and checkpoint.
It catches up completed store hours from each saved checkpoint, up to 48 hours per
scheduled run. Manual runs default to these three branches and 13 hours. GitHub
may delay scheduled runs, and the workflow must be on the repository's default
branch for the schedule to run.

The older `daily_simulator.yml` workflow is manual-only, so `MUM001` will no longer
generate rows automatically. Its existing Supabase data is kept. Check each
branch's first ingestion and database growth before adding further branches.

Three additional branches increase storage and compute use. Measure database
growth before adding more branches. Archive older training history to Parquet when
needed. No existing database rows are deleted by this implementation.
