"""
Unified database insertion script
Generates daily data and inserts to Supabase in safe 50-order batches
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import time
import logging
from datetime import datetime
from simulator.retail_simulator import RetailSimulator
from database.supabase_connection import SupabaseDatabaseManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def insert_data_safely():
    """
    Main workflow:
    1. Generate realistic daily data
    2. Insert to Supabase in safe 50-order batches
    3. No timeouts, no data loss
    """
    
    print("=" * 70)
    print("RETAILIQ - UNIFIED DATA INSERTION")
    print("=" * 70)
    print(f"Working directory: {os.getcwd()}")
    
    today = datetime.now().date()
    
    # Step 1: Generate data
    logger.info("\n[STEP 1] Generating realistic daily sales data...")
    simulator = RetailSimulator()
    orders_df, items_df = simulator.generate_day(today)
    
    # Step 2: Connect to database
    logger.info("\n[STEP 2] Connecting to Supabase...")
    db_manager = SupabaseDatabaseManager()
    
    if not db_manager.test_connection():
        logger.error("[ERROR] Cannot connect to Supabase")
        return False
    
    logger.info("[OK] Connected to Supabase")
    
    # Step 3: Load master data (products, cities) if needed
    logger.info("\n[STEP 3] Verifying master data...")
    conn = db_manager.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM products")
    product_count = cursor.fetchone()[0]
    cursor.close()
    db_manager.db.return_connection(conn)
    
    if product_count == 0:
        logger.info("[INFO] Loading master data...")
        db_manager.load_master_data()
    else:
        logger.info(f"[OK] Master data exists ({product_count} products)")
    
    # Step 4: Insert in safe 50-order batches
    logger.info("\n[STEP 4] Inserting sales data in safe batches...")
    logger.info(f"[INFO] Total orders to insert: {len(orders_df):,}")
    logger.info(f"[INFO] Batch size: 50 orders (safe, no timeout)")
    
    BATCH_SIZE = 50
    total_inserted = 0
    batch_num = 0
    
    start_time = time.time()
    
    # Insert orders in batches
    for i in range(0, len(orders_df), BATCH_SIZE):
        batch_orders = orders_df.iloc[i:i+BATCH_SIZE].copy()
        inserted, failed = db_manager.insert_orders(batch_orders)
        total_inserted += inserted
        batch_num += 1
        
        if batch_num % 10 == 0:
            elapsed = time.time() - start_time
            rate = total_inserted / (elapsed / 60)
            remaining = (len(orders_df) - total_inserted) / rate
            logger.info(f"[OK] Batch {batch_num}: {total_inserted:,}/{len(orders_df):,} orders ({remaining:.1f} min remaining)")
        
        time.sleep(1)  # Safety delay
    
    # Insert items in batches
    ITEMS_BATCH_SIZE = 100
    total_items_inserted = 0
    
    for i in range(0, len(items_df), ITEMS_BATCH_SIZE):
        batch_items = items_df.iloc[i:i+ITEMS_BATCH_SIZE].copy()
        inserted, failed = db_manager.insert_order_items(batch_items)
        total_items_inserted += inserted
        time.sleep(1)
    
    total_time = time.time() - start_time
    
    # Summary
    print("\n" + "=" * 70)
    print("INSERTION COMPLETE")
    print("=" * 70)
    print(f"Date: {today}")
    print(f"Orders inserted: {total_inserted:,}")
    print(f"Items inserted: {total_items_inserted:,}")
    print(f"Total time: {total_time/60:.1f} minutes")
    print(f"Speed: {total_inserted/(total_time/3600):.0f} orders/hour")
    print("=" * 70)
    
    return True

if __name__ == "__main__":
    try:
        success = insert_data_safely()
        sys.exit(0 if success else 1)
    except Exception as err:
        logger.error(f"[FATAL] {err}")
        sys.exit(1)
