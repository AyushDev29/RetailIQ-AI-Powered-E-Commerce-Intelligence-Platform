-- ============================================================================
-- Migration: Remove FK constraint on customers
-- Run this in Supabase SQL Editor to fix the schema
-- ============================================================================

-- Step 1: Drop the problematic foreign key constraint
ALTER TABLE orders DROP CONSTRAINT IF EXISTS orders_customer_id_fkey;

-- Step 2: Drop other FK constraints if they exist
ALTER TABLE order_items DROP CONSTRAINT IF EXISTS fk_order_items_order;
ALTER TABLE order_items ADD CONSTRAINT fk_order_items_order 
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE;

-- Done - now orders can be inserted without pre-existing customers
-- Customers are dynamically generated during order creation
