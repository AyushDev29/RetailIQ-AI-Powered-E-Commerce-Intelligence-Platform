-- ============================================================================
-- RetailIQ E-Commerce Intelligence Platform - Supabase PostgreSQL Schema
-- ============================================================================

-- ============================================================================
-- MASTER DATA TABLES
-- ============================================================================

-- Products Catalog
CREATE TABLE IF NOT EXISTS products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    mrp DECIMAL(12,2) NOT NULL,
    selling_price DECIMAL(12,2) NOT NULL,
    price_range_min DECIMAL(12,2),
    price_range_max DECIMAL(12,2),
    initial_stock INT,
    rating FLOAT,
    reviews_count INT,
    gst_rate FLOAT NOT NULL,
    category_weight INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(product_id)
);

CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_name ON products(product_name);

-- Cities
CREATE TABLE IF NOT EXISTS cities (
    city_id INT PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL UNIQUE,
    state VARCHAR(100) NOT NULL,
    population_weight INT,
    metro VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_cities_name ON cities(city_name);
CREATE INDEX idx_cities_state ON cities(state);

-- Customers (Optional - for reference only, NOT enforced via FK)
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT PRIMARY KEY,
    customer_segment VARCHAR(50) NOT NULL,
    city VARCHAR(100),
    registration_date DATE,
    lifetime_purchases INT DEFAULT 0,
    is_repeat_customer VARCHAR(10),
    loyalty_tier VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customers_segment ON customers(customer_segment);
CREATE INDEX idx_customers_city ON customers(city);

-- ============================================================================
-- TRANSACTION TABLES
-- ============================================================================

-- Orders (Main Transaction Table)
-- NO FK on customer_id - customers are dynamically generated
-- NO FK on delivery_city - for flexibility
CREATE TABLE IF NOT EXISTS orders (
    order_id BIGINT PRIMARY KEY,
    customer_id INT NOT NULL,
    customer_segment VARCHAR(50),
    order_datetime TIMESTAMP NOT NULL,
    order_date DATE NOT NULL,
    order_time TIME,
    total_amount DECIMAL(14,2) NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    order_status VARCHAR(50) NOT NULL,
    delivery_city VARCHAR(100),
    delivery_date DATE,
    num_items INT,
    is_simulated INT DEFAULT 1,
    is_historical INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX idx_orders_pk ON orders(order_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_datetime ON orders(order_datetime);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_payment ON orders(payment_method);
CREATE INDEX idx_orders_status ON orders(order_status);
CREATE INDEX idx_orders_city ON orders(delivery_city);
CREATE INDEX idx_orders_created ON orders(created_at);
CREATE INDEX idx_orders_date_status ON orders(order_date, order_status);

-- Order Items (Line Items)
CREATE TABLE IF NOT EXISTS order_items (
    item_id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    product_id INT NOT NULL,
    product_name VARCHAR(255),
    category VARCHAR(100),
    quantity INT NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    discount_percent INT DEFAULT 0,
    gst_rate FLOAT,
    item_total DECIMAL(14,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);

CREATE UNIQUE INDEX idx_order_items_pk ON order_items(item_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_order_items_category ON order_items(category);
CREATE INDEX idx_order_items_created ON order_items(created_at);

-- ============================================================================
-- ANALYTICS TABLES
-- ============================================================================

-- Daily Sales Summary
CREATE TABLE IF NOT EXISTS daily_sales_summary (
    summary_date DATE PRIMARY KEY,
    total_orders INT,
    total_items INT,
    total_revenue DECIMAL(16,2),
    avg_order_value DECIMAL(12,2),
    unique_customers INT,
    unique_cities INT,
    delivered_orders INT,
    returned_orders INT,
    cancelled_orders INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_daily_summary_date ON daily_sales_summary(summary_date);

-- Category Performance
CREATE TABLE IF NOT EXISTS category_performance (
    category VARCHAR(100) PRIMARY KEY,
    total_items_sold INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    avg_item_price DECIMAL(12,2),
    total_orders INT DEFAULT 0,
    avg_discount_percent FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- City Performance
CREATE TABLE IF NOT EXISTS city_performance (
    city_name VARCHAR(100) PRIMARY KEY,
    total_orders INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    unique_customers INT,
    avg_order_value DECIMAL(12,2),
    delivered_rate FLOAT,
    return_rate FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Customer Segment Performance
CREATE TABLE IF NOT EXISTS segment_performance (
    segment_name VARCHAR(50) PRIMARY KEY,
    total_customers INT,
    total_orders INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    avg_order_value DECIMAL(12,2),
    repeat_customer_rate FLOAT,
    avg_items_per_order FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Payment Method Analysis
CREATE TABLE IF NOT EXISTS payment_method_analysis (
    payment_method VARCHAR(50) PRIMARY KEY,
    total_orders INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    avg_order_value DECIMAL(12,2),
    payment_success_rate FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- ML/FORECASTING TABLES
-- ============================================================================

-- Sales Forecasts
CREATE TABLE IF NOT EXISTS sales_forecasts (
    forecast_id SERIAL PRIMARY KEY,
    forecast_date DATE NOT NULL,
    forecast_type VARCHAR(50) NOT NULL,
    forecast_target VARCHAR(100),
    predicted_revenue DECIMAL(14,2),
    predicted_orders INT,
    confidence_interval_lower DECIMAL(14,2),
    confidence_interval_upper DECIMAL(14,2),
    model_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_forecasts_date ON sales_forecasts(forecast_date);
CREATE INDEX idx_forecasts_type ON sales_forecasts(forecast_type);
CREATE INDEX idx_forecasts_target ON sales_forecasts(forecast_target);

-- ============================================================================
-- SYSTEM TABLES
-- ============================================================================

-- Data Ingestion Log
CREATE TABLE IF NOT EXISTS ingestion_log (
    log_id SERIAL PRIMARY KEY,
    ingestion_date DATE,
    orders_inserted INT,
    items_inserted INT,
    status VARCHAR(50),
    error_message TEXT,
    execution_time_seconds INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_ingestion_log_date ON ingestion_log(ingestion_date);
CREATE INDEX idx_ingestion_log_status ON ingestion_log(status);

-- ============================================================================
-- NOTES
-- ============================================================================
/*
PostgreSQL-specific schema for Supabase:
- NO FK constraint on orders.customer_id (customers are dynamically generated)
- NO FK constraint on orders.delivery_city (for flexibility)
- FK on order_items.order_id only (required for data integrity)
- Using BIGINT for IDs to handle large volumes
- Using TIMESTAMP for PostgreSQL compatibility
- Proper indexing for time-range queries and analytics
*/
