-- ============================================================================
-- E-Commerce Intelligence Platform - Database Schema
-- Indian Flipkart-style marketplace
-- ============================================================================

-- Create Database
CREATE DATABASE IF NOT EXISTS ecommerce_db;
USE ecommerce_db;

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
    INDEX idx_category (category),
    INDEX idx_product_name (product_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Cities
CREATE TABLE IF NOT EXISTS cities (
    city_id INT PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL UNIQUE,
    state VARCHAR(100) NOT NULL,
    population_weight INT,
    metro VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_city_name (city_name),
    INDEX idx_state (state)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Customers
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT PRIMARY KEY,
    customer_segment VARCHAR(50) NOT NULL,
    city VARCHAR(100) NOT NULL,
    registration_date DATE,
    lifetime_purchases INT DEFAULT 0,
    is_repeat_customer VARCHAR(10),
    loyalty_tier VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_customer_segment (customer_segment),
    INDEX idx_city (city),
    INDEX idx_registration_date (registration_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- TRANSACTION TABLES
-- ============================================================================

-- Orders (Main Transaction Table)
CREATE TABLE IF NOT EXISTS orders (
    order_id INT PRIMARY KEY,
    customer_id INT NOT NULL,
    customer_segment VARCHAR(50),
    order_datetime DATETIME NOT NULL,
    order_date DATE NOT NULL,
    order_time TIME,
    total_amount DECIMAL(14,2) NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    order_status VARCHAR(50) NOT NULL,
    delivery_city VARCHAR(100),
    delivery_date DATE,
    num_items INT,
    is_simulated TINYINT DEFAULT 1,
    is_historical TINYINT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (delivery_city) REFERENCES cities(city_name),
    
    INDEX idx_order_date (order_date),
    INDEX idx_order_datetime (order_datetime),
    INDEX idx_customer_id (customer_id),
    INDEX idx_payment_method (payment_method),
    INDEX idx_order_status (order_status),
    INDEX idx_delivery_city (delivery_city),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Order Items (Line Items)
CREATE TABLE IF NOT EXISTS order_items (
    item_id INT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    product_name VARCHAR(255),
    category VARCHAR(100),
    quantity INT NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    discount_percent INT DEFAULT 0,
    gst_rate FLOAT,
    item_total DECIMAL(14,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    
    INDEX idx_order_id (order_id),
    INDEX idx_product_id (product_id),
    INDEX idx_category (category),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_summary_date (summary_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Category Performance
CREATE TABLE IF NOT EXISTS category_performance (
    category VARCHAR(100) PRIMARY KEY,
    total_items_sold INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    avg_item_price DECIMAL(12,2),
    total_orders INT DEFAULT 0,
    avg_discount_percent FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- City Performance
CREATE TABLE IF NOT EXISTS city_performance (
    city_name VARCHAR(100) PRIMARY KEY,
    total_orders INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    unique_customers INT,
    avg_order_value DECIMAL(12,2),
    delivered_rate FLOAT,
    return_rate FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Customer Segment Performance
CREATE TABLE IF NOT EXISTS segment_performance (
    segment_name VARCHAR(50) PRIMARY KEY,
    total_customers INT,
    total_orders INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    avg_order_value DECIMAL(12,2),
    repeat_customer_rate FLOAT,
    avg_items_per_order FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Payment Method Analysis
CREATE TABLE IF NOT EXISTS payment_method_analysis (
    payment_method VARCHAR(50) PRIMARY KEY,
    total_orders INT DEFAULT 0,
    total_revenue DECIMAL(16,2) DEFAULT 0,
    avg_order_value DECIMAL(12,2),
    payment_success_rate FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- ML/FORECASTING TABLES
-- ============================================================================

-- Sales Forecasts
CREATE TABLE IF NOT EXISTS sales_forecasts (
    forecast_id INT PRIMARY KEY AUTO_INCREMENT,
    forecast_date DATE NOT NULL,
    forecast_type VARCHAR(50) NOT NULL,  -- 'daily', 'category', 'city'
    forecast_target VARCHAR(100),  -- category name or city name
    predicted_revenue DECIMAL(14,2),
    predicted_orders INT,
    confidence_interval_lower DECIMAL(14,2),
    confidence_interval_upper DECIMAL(14,2),
    model_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_forecast_date (forecast_date),
    INDEX idx_forecast_type (forecast_type),
    INDEX idx_forecast_target (forecast_target)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Product Recommendations
CREATE TABLE IF NOT EXISTS product_recommendations (
    recommendation_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    recommendation_score FLOAT,
    recommendation_type VARCHAR(50),  -- 'collaborative', 'content_based', 'popularity'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    
    INDEX idx_customer_id (customer_id),
    INDEX idx_product_id (product_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- SYSTEM TABLES
-- ============================================================================

-- Data Ingestion Log
CREATE TABLE IF NOT EXISTS ingestion_log (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    ingestion_date DATE,
    orders_inserted INT,
    items_inserted INT,
    status VARCHAR(50),  -- 'success', 'partial', 'failed'
    error_message TEXT,
    execution_time_seconds INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_ingestion_date (ingestion_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- VIEWS (Optional but useful)
-- ============================================================================

-- View: Daily Order Summary
CREATE OR REPLACE VIEW v_daily_order_summary AS
SELECT 
    DATE(order_datetime) as order_date,
    COUNT(*) as total_orders,
    SUM(total_amount) as total_revenue,
    AVG(total_amount) as avg_order_value,
    COUNT(DISTINCT customer_id) as unique_customers,
    COUNT(DISTINCT delivery_city) as cities_served,
    SUM(CASE WHEN order_status = 'Delivered' THEN 1 ELSE 0 END) as delivered,
    SUM(CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END) as returned,
    SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) as cancelled
FROM orders
GROUP BY DATE(order_datetime)
ORDER BY order_date DESC;

-- View: Hourly Sales Trend
CREATE OR REPLACE VIEW v_hourly_sales_trend AS
SELECT 
    DATE(order_datetime) as sale_date,
    HOUR(order_datetime) as hour,
    COUNT(*) as order_count,
    SUM(total_amount) as revenue,
    AVG(total_amount) as avg_order
FROM orders
GROUP BY DATE(order_datetime), HOUR(order_datetime)
ORDER BY sale_date DESC, hour;

-- View: Top Products by Revenue
CREATE OR REPLACE VIEW v_top_products AS
SELECT 
    oi.product_id,
    oi.product_name,
    oi.category,
    COUNT(*) as times_sold,
    SUM(oi.quantity) as total_quantity,
    SUM(oi.item_total) as total_revenue,
    AVG(oi.item_total) as avg_item_value
FROM order_items oi
GROUP BY oi.product_id, oi.product_name, oi.category
ORDER BY total_revenue DESC;

-- ============================================================================
-- TRIGGERS (Optional - for auto-updating summaries)
-- ============================================================================

-- Trigger to update category performance on order insert
DELIMITER //
CREATE TRIGGER tr_update_category_performance AFTER INSERT ON order_items
FOR EACH ROW
BEGIN
    INSERT INTO category_performance (category, total_items_sold, total_revenue, total_orders)
    VALUES (NEW.category, NEW.quantity, NEW.item_total, 1)
    ON DUPLICATE KEY UPDATE
        total_items_sold = total_items_sold + NEW.quantity,
        total_revenue = total_revenue + NEW.item_total,
        total_orders = total_orders + 1;
END//
DELIMITER ;

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Additional composite indexes for common queries
CREATE INDEX idx_orders_date_status ON orders(order_date, order_status);
CREATE INDEX idx_orders_city_date ON orders(delivery_city, order_date);
CREATE INDEX idx_orders_customer_date ON orders(customer_id, order_date);
CREATE INDEX idx_items_category_date ON order_items(category, created_at);

-- ============================================================================
-- INITIAL DATA LOAD
-- ============================================================================

-- These will be populated by the application

-- ============================================================================
-- NOTES
-- ============================================================================
/*
Database Design:
1. Master tables: products, cities, customers (reference data)
2. Transaction tables: orders, order_items (actual sales)
3. Analytics tables: daily summaries, category/city/segment performance
4. ML tables: forecasts, recommendations
5. System tables: ingestion logs

Indexing Strategy:
- Primary keys on IDs
- Foreign keys for referential integrity
- Date indexes for time-range queries
- Composite indexes for common JOIN patterns

Performance Considerations:
- Partitioning by date recommended for 100M+ rows
- Archive old data to separate tables
- Use views for complex aggregations
- Regular index maintenance (ANALYZE, OPTIMIZE)
*/
