"""
Database Connection and ORM Layer
Handles MySQL connection pooling and data insertion
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import mysql.connector
from mysql.connector import pooling
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConfig:
    """Database configuration"""
    
    # Default MySQL credentials - CHANGE THESE!
    HOST = os.getenv('DB_HOST', 'localhost')
    USER = os.getenv('DB_USER', 'root')
    PASSWORD = os.getenv('DB_PASSWORD', '')
    DATABASE = os.getenv('DB_NAME', 'ecommerce_db')
    PORT = int(os.getenv('DB_PORT', 3306))
    
    # Connection pool settings
    POOL_NAME = 'ecommerce_pool'
    POOL_SIZE = 5
    POOL_RESET_SESSION = True

class DatabaseConnection:
    """
    Handles MySQL database connections with connection pooling
    """
    
    _pool = None
    _instance = None
    
    def __new__(cls):
        """Singleton pattern"""
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize connection pool"""
        if self._pool is None:
            self._create_pool()
    
    @classmethod
    def _create_pool(cls):
        """Create connection pool"""
        try:
            cls._pool = pooling.MySQLConnectionPool(
                pool_name=DatabaseConfig.POOL_NAME,
                pool_size=DatabaseConfig.POOL_SIZE,
                pool_reset_session=DatabaseConfig.POOL_RESET_SESSION,
                host=DatabaseConfig.HOST,
                user=DatabaseConfig.USER,
                password=DatabaseConfig.PASSWORD,
                database=DatabaseConfig.DATABASE,
                port=DatabaseConfig.PORT,
                autocommit=False,
                raise_on_warnings=False
            )
            logger.info("[OK] Database connection pool created")
        except mysql.connector.Error as err:
            logger.error(f"[ERROR] Failed to create connection pool: {err}")
            raise
    
    @classmethod
    def get_connection(cls):
        """Get connection from pool"""
        try:
            conn = cls._pool.get_connection()
            logger.debug("[OK] Got connection from pool")
            return conn
        except mysql.connector.Error as err:
            logger.error(f"[ERROR] Failed to get connection: {err}")
            raise
    
    @classmethod
    def close_all_connections(cls):
        """Close all connections in pool"""
        if cls._pool:
            logger.info("[OK] Closing all database connections")

class DatabaseManager:
    """
    Manager for database operations
    Handles inserting orders, items, and updating analytics
    """
    
    def __init__(self):
        """Initialize database manager"""
        self.db = DatabaseConnection()
        self.orders_inserted = 0
        self.items_inserted = 0
        self.errors = []
    
    def test_connection(self):
        """Test database connectivity"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            logger.info("[OK] Database connection test successful")
            return True
        except mysql.connector.Error as err:
            logger.error(f"[ERROR] Database connection test failed: {err}")
            return False
    
    def insert_orders(self, orders_df):
        """
        Insert orders into database
        
        Args:
            orders_df: DataFrame with order data
            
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
        
        insert_query = """
        INSERT INTO orders (
            order_id, customer_id, customer_segment, order_datetime, 
            order_date, order_time, total_amount, payment_method, 
            order_status, delivery_city, delivery_date, num_items, 
            is_simulated, is_historical
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        try:
            for idx, row in orders_df.iterrows():
                try:
                    cursor.execute(insert_query, (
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
                        int(row['is_simulated']),
                        int(row['is_historical'])
                    ))
                    insert_count += 1
                    
                except mysql.connector.Error as err:
                    error_count += 1
                    error_msg = f"Row {idx}: {err}"
                    self.errors.append(error_msg)
                    logger.error(error_msg)
            
            conn.commit()
            logger.info(f"[OK] Inserted {insert_count} orders into database")
            
            if error_count > 0:
                logger.warning(f"[WARN] {error_count} orders failed to insert")
            
            self.orders_inserted = insert_count
            return insert_count, error_count
        
        except Exception as err:
            logger.error(f"[ERROR] Batch insert failed: {err}")
            conn.rollback()
            return 0, len(orders_df)
        
        finally:
            cursor.close()
            conn.close()
    
    def insert_order_items(self, items_df):
        """
        Insert order items into database
        
        Args:
            items_df: DataFrame with item data
            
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
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        try:
            for idx, row in items_df.iterrows():
                try:
                    cursor.execute(insert_query, (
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
                    ))
                    insert_count += 1
                    
                except mysql.connector.Error as err:
                    error_count += 1
                    error_msg = f"Item {idx}: {err}"
                    self.errors.append(error_msg)
                    logger.error(error_msg)
            
            conn.commit()
            logger.info(f"[OK] Inserted {insert_count} items into database")
            
            if error_count > 0:
                logger.warning(f"[WARN] {error_count} items failed to insert")
            
            self.items_inserted = insert_count
            return insert_count, error_count
        
        except Exception as err:
            logger.error(f"[ERROR] Batch item insert failed: {err}")
            conn.rollback()
            return 0, len(items_df)
        
        finally:
            cursor.close()
            conn.close()
    
    def load_master_data(self):
        """Load reference data (products, cities, customers) into database"""
        
        logger.info("[INFO] Loading master data...")
        
        try:
            # Load from CSVs
            products_df = pd.read_csv('../data/products_catalog.csv')
            cities_df = pd.read_csv('../data/cities.csv')
            customers_df = pd.read_csv('../data/customers_base.csv')
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Insert products
            products_query = """
            INSERT IGNORE INTO products (
                product_id, product_name, category, mrp, selling_price,
                price_range_min, price_range_max, initial_stock, rating,
                reviews_count, gst_rate, category_weight
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            for _, row in products_df.iterrows():
                cursor.execute(products_query, (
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
            
            conn.commit()
            logger.info(f"[OK] Loaded {len(products_df)} products")
            
            # Insert cities
            cities_query = """
            INSERT IGNORE INTO cities (
                city_id, city_name, state, population_weight, metro
            ) VALUES (%s, %s, %s, %s, %s)
            """
            
            for _, row in cities_df.iterrows():
                cursor.execute(cities_query, (
                    int(row['city_id']),
                    str(row['city_name']),
                    str(row['state']),
                    int(row['population_weight']),
                    str(row['metro'])
                ))
            
            conn.commit()
            logger.info(f"[OK] Loaded {len(cities_df)} cities")
            
            # Insert customers
            customers_query = """
            INSERT IGNORE INTO customers (
                customer_id, customer_segment, city, registration_date,
                is_repeat_customer, loyalty_tier
            ) VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            for _, row in customers_df.iterrows():
                cursor.execute(customers_query, (
                    int(row['customer_id']),
                    str(row['customer_segment']),
                    str(row['city']),
                    pd.to_datetime(row['registration_date']).date(),
                    str(row['is_repeat_customer']),
                    str(row['loyalty_tier'])
                ))
            
            conn.commit()
            logger.info(f"[OK] Loaded {len(customers_df)} customers")
            
            cursor.close()
            conn.close()
            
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
            conn.close()
            return count
        except Exception as err:
            logger.error(f"[ERROR] Failed to get order count: {err}")
            return 0
    
    def log_ingestion(self, orders_count, items_count, status, error_msg=None):
        """Log data ingestion event"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            insert_query = """
            INSERT INTO ingestion_log (
                ingestion_date, orders_inserted, items_inserted, status, error_message
            ) VALUES (%s, %s, %s, %s, %s)
            """
            
            cursor.execute(insert_query, (
                datetime.now().date(),
                orders_count,
                items_count,
                status,
                error_msg
            ))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            logger.info(f"[OK] Logged ingestion event")
        
        except Exception as err:
            logger.error(f"[ERROR] Failed to log ingestion: {err}")

# MAIN - Test
if __name__ == "__main__":
    print("=" * 70)
    print("DATABASE CONNECTION TEST")
    print("=" * 70)
    
    db_manager = DatabaseManager()
    
    # Test connection
    print("\n1. Testing database connection...")
    if db_manager.test_connection():
        print("[SUCCESS] Database is accessible")
    else:
        print("[FAILED] Cannot connect to database")
        print(f"   Config: {DatabaseConfig.HOST}:{DatabaseConfig.PORT}")
        print(f"   Database: {DatabaseConfig.DATABASE}")
        print(f"   User: {DatabaseConfig.USER}")
        sys.exit(1)
    
    # Check order count
    print("\n2. Checking existing data...")
    order_count = db_manager.get_order_count()
    print(f"[OK] Total orders in database: {order_count:,}")
    
    print("\n" + "=" * 70)
    print("[INFO] Database manager ready")
    print("=" * 70)
