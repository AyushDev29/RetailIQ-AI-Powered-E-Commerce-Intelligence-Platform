-- Additive company simulation tables. Existing POS tables remain unchanged.
CREATE TABLE IF NOT EXISTS retailiq.company_hourly (
    store_id text NOT NULL REFERENCES retailiq.stores(store_id),
    hour_start timestamptz NOT NULL,
    summary jsonb NOT NULL,
    PRIMARY KEY (store_id, hour_start)
);

CREATE TABLE IF NOT EXISTS retailiq.company_events (
    event_id text PRIMARY KEY,
    store_id text NOT NULL REFERENCES retailiq.stores(store_id),
    hour_start timestamptz NOT NULL,
    department text NOT NULL,
    kind text NOT NULL,
    title text NOT NULL,
    details jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS company_events_store_hour
    ON retailiq.company_events(store_id, hour_start DESC);

CREATE TABLE IF NOT EXISTS retailiq.company_orders (
    order_id text PRIMARY KEY,
    store_id text NOT NULL REFERENCES retailiq.stores(store_id),
    sku text NOT NULL REFERENCES retailiq.products(sku),
    supplier_id text NOT NULL,
    supplier_name text NOT NULL,
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_cost_paise bigint NOT NULL CHECK (unit_cost_paise > 0),
    total_paise bigint NOT NULL CHECK (total_paise > 0),
    placed_at timestamptz NOT NULL,
    due_at timestamptz NOT NULL,
    status text NOT NULL CHECK (status IN ('APPROVED', 'REJECTED', 'RECEIVED'))
);
CREATE INDEX IF NOT EXISTS company_orders_store_status
    ON retailiq.company_orders(store_id, status);
