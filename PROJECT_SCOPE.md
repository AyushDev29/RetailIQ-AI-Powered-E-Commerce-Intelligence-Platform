# Retail Store Simulator: Agreed Direction

Updated: 17 December 2026

## Goal

Build a fast, realistic **physical retail store** simulation and analytics project:

**Store activity → Supabase/PostgreSQL → live operations dashboard → ML training and forecasts → forecast-versus-actual dashboard.**

The target is a **DMart-style Indian supermarket/hypermarket**, with a broad grocery, FMCG, home-care, personal-care, apparel, household, and general-merchandise assortment. Include familiar Indian brands, Indian retail private labels, and international/imported brands that are actually sold in India. The existing project is e-commerce-shaped and its current catalog is largely placeholder electronics/accessories; preserve it for reference, but create a separate evidence-based store catalog. Do not carry over online-only assumptions such as shipping and delivery.

DMart's public materials describe a broad foods, non-food FMCG, and general merchandise/apparel mix; its online assortment lists brands including Amul, Tata, Britannia, Ferrero Rocher, Hershey's, Kellogg's, Borges, and DMart Premia. See [DMart investor presentation](https://api.dmartindia.com/corporate/content/file/v1/2/b3c1y5is0rrE3CQn9rMPn6Ic1736607670/Investor%20Presentation%20for%20the%20half%20year%20ended%2031st%20December%2C%202024.pdf#page=5) and [DMart Ready assortment](https://uat.dmart.in/?cp=400053&uuid=68ca701da2ceab245a056bbfd27a291cDf9423055d8e99e742342f17eb58fd88c). A [current Mumbai price-comparison listing](https://bow.letstalkgizmo.com/category/sugar-salt-spices) shows branded products with selling price and MRP; prices vary by location and date.

## What the store simulator should represent

- Shoppers entering a store and making zero or one/multiple purchases.
- POS transactions with baskets containing one or more products.
- Store hours, weekday/season patterns, rush periods, promotions, payment types, returns, and product availability.
- Inventory changing as sales and returns occur; stockouts should constrain sales rather than allow unlimited purchases.
- Stable IDs and repeatable runs so rerunning a time window does not create duplicate sales.
- Shelf/receipt labels that show real brand and product name, pack size/unit, MRP, store selling price, discount, batch/expiry where relevant, and a barcode field only when a real barcode is sourced.
- Indian and imported assortments found in Indian retail; track **brand country** separately from **country of manufacture** so a foreign brand made in India is not mislabeled as an imported item.
- Price provenance per SKU: source URL, source retailer, city/pincode, observed date, MRP, and observed selling price. Treat observed prices as a dated sample, not as universal or guaranteed current store prices.
- Configurable simulation speed and scale, with batch generation/inserts rather than a slow Python loop per item.

## Build sequence

1. **Store catalog** is available in `data/retail_products.csv` and `data/retail_catalog_assumptions.csv`. It combines dated public price references with labeled estimates and can be expanded.
2. **Local simulator** is available through `simulate_store.py`. It generates hourly footfall, receipts, basket lines and stock movements. `validate_store_run.py` checks the output. See [STORE_SIMULATOR.md](STORE_SIMULATOR.md).
3. **Reshape Supabase schema and ingestion.** Use stores, products, POS transactions, transaction items, inventory movements, and forecast results. Insert in batches with stable keys and safe retries. Do not upload the existing e-commerce output as if it were store data.
4. **Build the live operations dashboard.** Read Supabase data for sales, transaction count, average basket, hourly traffic/sales, top products, payment mix, returns, and low stock. Show freshness and handle empty data.
5. **Create an ML baseline and training pipeline.** Forecast a clearly defined target, initially product demand per store per day (or per hour if there is enough data). Use only history available before each forecast; compare to a simple baseline and keep a time-based validation split.
6. **Build a forecast-versus-actual dashboard.** Join predictions to observed outcomes by store, product, and forecast period. Show prediction beside actuals and MAE/RMSE (MAPE only where actuals are nonzero). Label incomplete periods and model version/training date.
7. **Automate after the local path is reliable.** Then schedule data generation, dashboard refresh, and model training/inference; deploy after successful end-to-end verification.

## Make it fast and believable

- Avoid per-order DataFrame sampling, repeated global random seeding, and one-row database calls.
- Generate arrays/batches, use one controlled random generator, and batch insert transactions/items.
- Model traffic and conversion separately; derive receipts from shoppers and realistic basket rules.
- Keep stock, sales, returns, discounts, and revenue internally consistent.
- Start with a manageable volume and add a speed/volume setting instead of hardcoding tens of thousands of sales every run.
- Record simulator parameters and random seed for reproducible experiments.

## Existing workspace audit

This is a file-based audit; database contents and successful Supabase/GitHub runs have not been verified.

| Area | Present now | Work needed for the new goal |
| --- | --- | --- |
| Product catalog | Store starter assortment available | Expand sourced coverage and replace illustrative prices with verified regional prices over time. |
| Store data | Configurable store profile and traffic generated | Add further store profiles and validate assumptions against observed store data. |
| Simulator | Local store simulator and output validator available | Connect the generated windows to Supabase in the next stage. |
| Database | Store schema and batch uploader implemented | Configure the new Supabase connection and verify the first hosted run. |
| Automation | Hourly GitHub Actions workflow configured | Verify scheduled runs after the connection secret is configured. |
| Operations dashboard | Not present | Build Supabase-backed live sales and inventory dashboard. |
| ML | Not present | Establish demand forecast target, baseline, leakage-safe training, and prediction storage. |
| Forecast comparison | Not present | Add actual-versus-predicted views and error metrics by completed period. |

The local store simulator, Supabase uploader and scheduled workflow are implemented. The hosted connection remains to be verified. Dashboards and ML remain to be built. `version_1/` duplicates parts of the original tree and should remain an archive until a canonical copy is settled. Generated CSVs and historical workbook should be retained until their use is decided.
