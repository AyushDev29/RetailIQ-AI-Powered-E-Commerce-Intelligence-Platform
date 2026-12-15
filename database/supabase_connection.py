"""
Supabase PostgreSQL Connection and Manager
Handles Supabase connection pooling and safe batch data insertion
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Load environment variables from .env file (local dev only)
# GitHub Actions will pass secrets as env vars directly
try:
    from dotenv import load_dotenv
    env_file = os.path.join(os.path.dirname(__file__), '..', '.env')
    if os.path.exists(env_file):
        load_dotenv(env_file)
except ImportError:
    pass

import psycopg2
from psycopg2 import pool
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SupabaseConfig:
    """Supabase PostgreSQL configuration from environment variables"""
    
    HOST = os.getenv('DB_HOST', 'db.mnmslgcxkldjlulvdsqr.supabase.co')
    USER = os.getenv('DB_USER', 'postgres')
    PASSWORD = os.getenv('DB_PASSWORD', '')
    DATABASE = os.getenv('DB_NAME', 'postgres')
    PORT = int(os.getenv('DB_PORT', 5432))
    
    # Connection pool settings
    POOL_MIN_SIZE = 2
    POOL_MAX_SIZE = 10

class SupabaseConnection:
    """
    Handles Supabase PostgreSQL connections with connection pooling
    """
    
    _pool = None
    _instance = None
    
    def __new__(cls):
        """Singleton pattern"""
        if cls._instance is None:
            cls._instance = super(SupabaseConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize connection pool"""
        if self._pool is None:
            self._create_pool()
    
    @classmethod
    def _create_pool(cls):
        """Create connection pool"""
        try:
            logger.info(f"[INFO] Connecting to: {SupabaseConfig.HOST}:{SupabaseConfig.PORT} as {SupabaseConfig.USER}")
            cls._pool = pool.SimpleConnectionPool(
                minconn=SupabaseConfig.POOL_MIN_SIZE,
                maxconn=SupabaseConfig.POOL_MAX_SIZE,
                host=SupabaseConfig.HOST,
                user=SupabaseConfig.USER,
                password=SupabaseConfig.PASSWORD,
                database=SupabaseConfig.DATABASE,
                port=SupabaseConfig.PORT,
                connect_timeout=10
            )
            logger.info("[OK] Supabase connection pool created")
        except psycopg2.Error as err:
            logger.error(f"[ERROR] Failed to create connection pool: {err}")
            logger.error(f"[DEBUG] Config: {SupabaseConfig.HOST}:{SupabaseConfig.PORT}/{SupabaseConfig.DATABASE} user={SupabaseConfig.USER}")
            raise
    
    @classmethod
    def get_connection(cls):
        """Get connection from pool"""
        try:
            conn = cls._pool.getconn()
            logger.debug("[OK] Got connection from pool")
            return conn
        except psycopg2.Error as err:
            logger.error(f"[ERROR] Failed to get connection: {err}")
            raise
    
    @classmethod
    def return_connection(cls, conn):
        """Return connection to pool"""
        if cls._pool:
            cls._pool.putconn(conn)
    
    @classmethod
    def close_all_connections(cls):
        """Close all connections in pool"""
        if cls._pool:
            cls._pool.closeall()
            logger.info("[OK] All database connections closed")

class SupabaseDatabaseManager:
    """
    Manager for Supabase database operations
    Handles inserting orders, items, and updating analytics
    Uses safe batch inserts (50 orders per batch) to avoid timeouts
    """
    
    def __init__(self):
        """Initialize database manager"""
        self.db = SupabaseConnection()
        self.orders_inserted = 0
        self.items_inserted = 0
        self.errors = []
    
    def test_connection(self):
        """Test Supabase connectivity"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            cursor.close()
            self.db.return_connection(conn)
            
            logger.info("[OK] Supabase connection test successful")
            return True
        except psycopg2.Error as err:
            logger.error(f"[ERROR] Supabase connection test failed: {err}")
            return False
    
    def insert_orders(self, orders_df):
        """
        Insert orders into Supabase in SAFE batches
        Uses direct SQL INSERT to avoid timeouts
        
        Args:
            orders_df: DataFrame with order data (max 50 orders)
            
        Returns:
            (num_inserted, num_failed)
        """
        
        if orders_df is None or len(orders_df) == 0:
            logger.warning("[WARN] No orders to insert")
            return 0, 0
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        insert_count = 0
        error_count = 0
        
        # Bulk insert query for PostgreSQL
        insert_query = """
        INSERT INTO orders (
            order_id, customer_id, customer_segment, order_datetime, 
            order_date, order_time, total_amount, payment_method, 
            order_status, delivery_city, delivery_date, num_items, 
            is_simulated, is_historical
        ) VALUES %s
        ON CONFLICT (order_id) DO NOTHING
        """
        
        try:
            # Build VALUES tuples
            values = []
            for idx, row in orders_df.iterrows():
                try:
                    value_tuple = (
                        int(row['order_id']),
                        int(row['customer_id']),
                        str(row['customer_segment']),
                        row['order_datetime'],
                        row['order_date'],
                        row['order_time'],
                        float(row['total_amount']),
                        str(row['payment_method']),
                        str(row['order_status']),
                        str(row['delivery_city']),
                        row['delivery_date'] if pd.notna(row['delivery_date']) else None,
                        int(row['num_items']),
                        bool(row['is_simulated']),
                        bool(row['is_historical'])
                    )
                    values.append(value_tuple)
                except Exception as e:
                    error_count += 1
                    logger.error(f"[ERROR] Row {idx}: {e}")
            
            # Execute bulk insert
            if values:
                from psycopg2.extras import execute_values
                execute_values(cursor, insert_query, values, fetch=False)
                conn.commit()
                insert_count = len(values)
                logger.info(f"[OK] Inserted {insert_count} orders into Supabase")
            
            self.orders_inserted = insert_count
            return insert_count, error_count
        
        except Exception as err:
            logger.error(f"[ERROR] Batch insert failed: {err}")
            conn.rollback()
            return 0, len(orders_df)
        
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def insert_order_items(self, items_df):
        """
        Insert order items into Supabase in SAFE batches
        
        Args:
            items_df: DataFrame with item data (max 100 items)
            
        Returns:
            (num_inserted, num_failed)
        """
        
        if items_df is None or len(items_df) == 0:
            logger.warning("[WARN] No items to insert")
            return 0, 0
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        insert_count = 0
        error_count = 0
        
        insert_query = """
        INSERT INTO order_items (
            item_id, order_id, product_id, product_name, category, 
            quantity, unit_price, discount_percent, gst_rate, item_total
        ) VALUES %s
        ON CONFLICT (item_id) DO NOTHING
        """
        
        try:
            # Build VALUES tuples
            values = []
            for idx, row in items_df.iterrows():
                try:
                    value_tuple = (
                        int(row['item_id']),
                        int(row['order_id']),
                        int(row['product_id']),
                        str(row['product_name']),
                        str(row['category']),
                        int(row['quantity']),
                        float(row['unit_price']),
                        int(row['discount_percent']),
                        float(row['gst_rate']),
                        float(row['item_total'])
                    )
                    values.append(value_tuple)
                except Exception as e:
                    error_count += 1
                    logger.error(f"[ERROR] Item {idx}: {e}")
            
            # Execute bulk insert
            if values:
                from psycopg2.extras import execute_values
                execute_values(cursor, insert_query, values, fetch=False)
                conn.commit()
                insert_count = len(values)
                logger.info(f"[OK] Inserted {insert_count} items into Supabase")
            
            self.items_inserted = insert_count
            return insert_count, error_count
        
        except Exception as err:
            logger.error(f"[ERROR] Batch item insert failed: {err}")
            conn.rollback()
            return 0, len(items_df)
        
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def load_master_data(self):
        """Load reference data (products, cities) into Supabase"""
        
        logger.info("[INFO] Loading master data...")
        
        try:
            # Load from CSVs - use absolute path
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            products_df = pd.read_csv(os.path.join(base_dir, 'data', 'products_catalog.csv'))
            cities_df = pd.read_csv(os.path.join(base_dir, 'data', 'cities.csv'))
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Insert products
            products_query = """
            INSERT INTO products (
                product_id, product_name, category, mrp, selling_price,
                price_range_min, price_range_max, initial_stock, rating,
                reviews_count, gst_rate, category_weight
            ) VALUES %s
            ON CONFLICT (product_id) DO NOTHING
            """
            
            # Build product values
            product_values = []
            for _, row in products_df.iterrows():
                product_values.append((
                    int(row['product_id']),
                    str(row['product_name']),
                    str(row['category']),
                    float(row['mrp']),
                    float(row['selling_price']),
                    float(row['price_range_min']),
                    float(row['price_range_max']),
                    int(row['initial_stock']) if pd.notna(row['initial_stock']) else 0,
                    float(row['rating']) if pd.notna(row['rating']) else 0,
                    int(row['reviews_count']) if pd.notna(row['reviews_count']) else 0,
                    float(row['gst_rate']),
                    int(row['category_weight']) if pd.notna(row['category_weight']) else 0
                ))
            
            if product_values:
                from psycopg2.extras import execute_values
                execute_values(cursor, products_query, product_values, fetch=False)
                conn.commit()
                logger.info(f"[OK] Loaded {len(product_values)} products")
            
            # Insert cities
            cities_query = """
            INSERT INTO cities (
                city_id, city_name, state, population_weight, metro
            ) VALUES %s
            ON CONFLICT (city_id) DO NOTHING
            """
            
            # Build city values
            city_values = []
            for _, row in cities_df.iterrows():
                city_values.append((
                    int(row['city_id']),
                    str(row['city_name']),
                    str(row['state']),
                    int(row['population_weight']),
                    str(row['metro'])
                ))
            
            if city_values:
                from psycopg2.extras import execute_values
                execute_values(cursor, cities_query, city_values, fetch=False)
                conn.commit()
                logger.info(f"[OK] Loaded {len(city_values)} cities")
            
            cursor.close()
            self.db.return_connection(conn)
            
            return True
        
        except Exception as err:
            logger.error(f"[ERROR] Failed to load master data: {err}")
            return False
    
    def get_order_count(self):
        """Get total orders in database"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM orders")
            count = cursor.fetchone()[0]
            cursor.close()
            self.db.return_connection(conn)
            return count
        except Exception as err:
            logger.error(f"[ERROR] Failed to get order count: {err}")
            return 0

# MAIN - Test
if __name__ == "__main__":
    print("=" * 70)
    print("SUPABASE CONNECTION TEST")
    print("=" * 70)
    
    db_manager = SupabaseDatabaseManager()
    
    # Test connection
    print("\n1. Testing Supabase connection...")
    if db_manager.test_connection():
        print("[SUCCESS] Supabase is accessible")
    else:
        print("[FAILED] Cannot connect to Supabase")
        print(f"   Config: {SupabaseConfig.HOST}:{SupabaseConfig.PORT}")
        print(f"   Database: {SupabaseConfig.DATABASE}")
        print(f"   User: {SupabaseConfig.USER}")
        sys.exit(1)
    
    # Check order count
    print("\n2. Checking existing data...")
    order_count = db_manager.get_order_count()
    print(f"[OK] Total orders in Supabase: {order_count:,}")
    
    print("\n" + "=" * 70)
    print("[INFO] Supabase database manager ready")
    print("=" * 70)
