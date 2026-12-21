-- Physical store simulation tables. Existing e-commerce tables are untouched.
CREATE SCHEMA IF NOT EXISTS retailiq;

CREATE TABLE IF NOT EXISTS retailiq.stores (
    store_id text PRIMARY KEY,
    city text NOT NULL,
    profile jsonb NOT NULL
);

CREATE TABLE IF NOT EXISTS retailiq.products (
    sku text PRIMARY KEY,
    department text NOT NULL,
    category text NOT NULL,
    brand text NOT NULL,
    product_name text NOT NULL,
    pack_size text NOT NULL,
    unit text NOT NULL,
    brand_country text,
    market_presence text,
    country_of_manufacture text,
    barcode text,
    mrp_paise bigint NOT NULL CHECK (mrp_paise > 0),
    shelf_price_paise bigint NOT NULL CHECK (shelf_price_paise > 0 AND shelf_price_paise <= mrp_paise),
    price_basis text,
    price_city text,
    price_retailer text,
    price_checked_on text,
    price_source_url text,
    shelf_life_days integer NOT NULL,
    temperature_zone text NOT NULL,
    target_stock integer NOT NULL,
    demand_weight double precision NOT NULL
);

CREATE TABLE IF NOT EXISTS retailiq.transactions (
    transaction_id text PRIMARY KEY,
    store_id text NOT NULL REFERENCES retailiq.stores(store_id),
    occurred_at timestamptz NOT NULL,
    transaction_type text NOT NULL CHECK (transaction_type IN ('SALE', 'RETURN')),
    original_transaction_id text REFERENCES retailiq.transactions(transaction_id),
    customer_id text,
    payment_method text NOT NULL,
    line_count integer NOT NULL,
    unit_count integer NOT NULL,
    gross_paise bigint NOT NULL,
    discount_paise bigint NOT NULL,
    net_paise bigint NOT NULL,
    CHECK (gross_paise - discount_paise = net_paise)
);

CREATE TABLE IF NOT EXISTS retailiq.transaction_items (
    item_id text PRIMARY KEY,
    transaction_id text NOT NULL REFERENCES retailiq.transactions(transaction_id),
    sku text NOT NULL REFERENCES retailiq.products(sku),
    brand text NOT NULL,
    product_name text NOT NULL,
    pack_size text NOT NULL,
    unit text NOT NULL,
    barcode text,
    batch_id text NOT NULL,
    expiry_date date,
    quantity integer NOT NULL,
    mrp_paise bigint NOT NULL,
    shelf_price_paise bigint NOT NULL,
    unit_paid_paise bigint NOT NULL,
    discount_paise bigint NOT NULL,
    line_total_paise bigint NOT NULL,
    CHECK (quantity * unit_paid_paise = line_total_paise)
);

CREATE TABLE IF NOT EXISTS retailiq.inventory_movements (
    store_id text NOT NULL REFERENCES retailiq.stores(store_id),
    movement_id text NOT NULL,
    occurred_at timestamptz NOT NULL,
    sku text NOT NULL REFERENCES retailiq.products(sku),
    batch_id text NOT NULL,
    movement_type text NOT NULL,
    quantity_change integer NOT NULL,
    stock_after integer NOT NULL CHECK (stock_after >= 0),
    reference_id text NOT NULL,
    PRIMARY KEY (store_id, movement_id)
);

CREATE TABLE IF NOT EXISTS retailiq.hourly_traffic (
    store_id text NOT NULL REFERENCES retailiq.stores(store_id),
    hour_start timestamptz NOT NULL,
    visitors integer NOT NULL,
    checkout_visitors integer NOT NULL,
    completed_sales integer NOT NULL,
    sale_event integer NOT NULL,
    PRIMARY KEY (store_id, hour_start)
);

CREATE TABLE IF NOT EXISTS retailiq.simulator_state (
    store_id text PRIMARY KEY REFERENCES retailiq.stores(store_id),
    state jsonb NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS retailiq.ingested_windows (
    store_id text NOT NULL REFERENCES retailiq.stores(store_id),
    hour_start timestamptz NOT NULL,
    row_counts jsonb NOT NULL,
    ingested_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (store_id, hour_start)
);

CREATE INDEX IF NOT EXISTS retailiq_transactions_store_time ON retailiq.transactions(store_id, occurred_at);
CREATE INDEX IF NOT EXISTS retailiq_items_sku ON retailiq.transaction_items(sku);
CREATE INDEX IF NOT EXISTS retailiq_items_transaction ON retailiq.transaction_items(transaction_id);
CREATE INDEX IF NOT EXISTS retailiq_movements_store_sku_time
    ON retailiq.inventory_movements(store_id, sku, occurred_at);
