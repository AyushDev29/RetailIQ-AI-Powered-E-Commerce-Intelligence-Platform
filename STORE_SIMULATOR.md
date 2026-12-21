# Store simulator

The simulator models a fictional DMart-style Indian hypermarket. It generates local files for later ingestion into Supabase. It does not connect to or modify the database.

## Run

From the project root, using Python 3.10 or newer

```powershell
python simulate_store.py --start 2026-12-20 --hours 26 --output output/store_simulation/sample
python validate_store_run.py output/store_simulation/sample
```

A run advances one open hour at a time. The default store opens at 09:00 and closes at 22:00 India time. Resume the same output directory by omitting `--start`.

```powershell
python simulate_store.py --hours 13 --output output/store_simulation/sample
```

For scheduled use, `--live` generates only completed hours up to the current time in India. On a new run it starts at today's opening unless `--start` is supplied.

```powershell
python simulate_store.py --live --hours 13
```

Use `--help` for store ID, opening hours, visitor volume, conversion, seed, and catalog options. Each store needs its own output directory. Start a new directory when changing the catalog or simulation settings.

## Generated files

The run directory contains `products.csv`, `store_profile.json`, and `state.json`. Each folder under `windows/` contains

- `transactions.csv` for sales and linked refunds
- `transaction_items.csv` for SKU, batch, quantity and prices
- `inventory_movements.csv` for opening stock, replenishment, sales, sellable returns and expiry
- `hourly_traffic.csv` for visitors, checkout attempts and completed sales
- `manifest.json` and `state_after.json` for the window and restart recovery

Amounts use integer paise. A sale's gross value uses MRP for packaged goods and the reference ceiling price for loose produce. Discount includes the shelf markdown and any promotion. Refunds use negative amounts and quantities. Nonperishable products have an empty expiry date in receipt lines. All timestamps include the India offset.

## Assumptions

Traffic varies by hour, weekday, promotions and season. Baskets favor related departments. Stock is allocated by earliest expiry, and unavailable units cannot be sold. Replenishment happens at opening when stock falls below the configured threshold. Returns are scheduled from actual prior sale lines. Only sellable, unexpired returns reenter stock.

The catalog combines dated public price references with explicitly marked illustrative Mumbai estimates. Prices, availability, pack sizes and shelf lives can vary. The catalog is a starter assortment and does not claim to reproduce an actual store inventory. Product barcodes and manufacture countries remain unknown where no verified value was supplied. Brand country does not establish manufacture country.

The validator checks receipt arithmetic, unique identifiers, linked returns, inventory balances and traffic counts across the generated windows.
