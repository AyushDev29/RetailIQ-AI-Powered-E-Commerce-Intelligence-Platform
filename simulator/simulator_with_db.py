"""
Live Sales Simulator with Database Integration
Generates realistic daily sales and automatically inserts into MySQL database
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from live_sales_simulator import LiveSalesSimulator
from database.connection import DatabaseManager
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SimulatorWithDatabase:
    """
    Integrates the live sales simulator with database
    Generates sales and inserts into MySQL automatically
    """
    
    def __init__(self):
        """Initialize simulator and database connection"""
        logger.info("[INIT] Initializing Simulator with Database Integration...")
        
        self.simulator = LiveSalesSimulator()
        self.db_manager = DatabaseManager()
        
        # Test database connection
        if not self.db_manager.test_connection():
            logger.error("[ERROR] Cannot connect to database. Please check configuration.")
            raise Exception("Database connection failed")
        
        logger.info("[OK] Simulator and Database ready")
    
    def load_master_data(self):
        """Load reference data into database (one-time setup)"""
        logger.info("[INFO] Loading master data into database...")
        
        if self.db_manager.load_master_data():
            logger.info("[OK] Master data loaded successfully")
            return True
        else:
            logger.error("[ERROR] Failed to load master data")
            return False
    
    def simulate_and_insert_day(self, simulation_date=None):
        """
        Simulate a full day and insert all data into database
        
        Args:
            simulation_date: Date to simulate (default: today)
            
        Returns:
            (orders_inserted, items_inserted)
        """
        
        if simulation_date is None:
            simulation_date = datetime.now().date()
        
        logger.info(f"\n{'='*70}")
        logger.info(f"SIMULATING AND INSERTING: {simulation_date}")
        logger.info(f"{'='*70}")
        
        try:
            # Step 1: Generate orders and items
            logger.info("[STEP 1/3] Generating orders...")
            orders_df, items_df = self.simulator.simulate_day(simulation_date)
            
            orders_count = len(orders_df)
            items_count = len(items_df)
            
            logger.info(f"[OK] Generated {orders_count:,} orders and {items_count:,} items")
            
            # Step 2: Insert orders into database
            logger.info("[STEP 2/3] Inserting orders into database...")
            orders_inserted, orders_failed = self.db_manager.insert_orders(orders_df)
            
            if orders_failed > 0:
                logger.warning(f"[WARN] {orders_failed} orders failed to insert")
            
            # Step 3: Insert items into database
            logger.info("[STEP 3/3] Inserting items into database...")
            items_inserted, items_failed = self.db_manager.insert_order_items(items_df)
            
            if items_failed > 0:
                logger.warning(f"[WARN] {items_failed} items failed to insert")
            
            # Log the ingestion
            status = 'success' if (orders_failed == 0 and items_failed == 0) else 'partial'
            error_msg = None if orders_failed == 0 else f"{orders_failed} orders, {items_failed} items failed"
            
            self.db_manager.log_ingestion(orders_inserted, items_inserted, status, error_msg)
            
            # Print summary
            total_revenue = orders_df['total_amount'].sum()
            avg_order = orders_df['total_amount'].mean()
            
            logger.info(f"\n{'='*70}")
            logger.info(f"INSERTION SUMMARY")
            logger.info(f"{'='*70}")
            logger.info(f"Orders Inserted: {orders_inserted:,} / {orders_count:,}")
            logger.info(f"Items Inserted: {items_inserted:,} / {items_count:,}")
            logger.info(f"Total Revenue: INR {total_revenue:,.0f}")
            logger.info(f"Average Order: INR {avg_order:,.0f}")
            logger.info(f"Status: {status.upper()}")
            
            if self.db_manager.errors:
                logger.warning(f"\nErrors encountered ({len(self.db_manager.errors)}):")
                for error in self.db_manager.errors[:5]:  # Show first 5
                    logger.warning(f"  - {error}")
            
            # Also save to CSV for reference
            logger.info("\n[INFO] Saving to CSV for reference...")
            self.simulator.save_to_csv(simulation_date.strftime("%Y-%m-%d"))
            
            logger.info(f"\n[SUCCESS] Daily simulation and insertion complete!")
            logger.info(f"{'='*70}\n")
            
            return orders_inserted, items_inserted
        
        except Exception as err:
            logger.error(f"[ERROR] Simulation and insertion failed: {err}")
            self.db_manager.log_ingestion(0, 0, 'failed', str(err))
            return 0, 0
    
    def simulate_multiple_days(self, num_days=7, start_date=None):
        """
        Simulate and insert multiple days of data
        
        Args:
            num_days: Number of days to simulate
            start_date: Starting date (default: today)
            
        Returns:
            Total (orders_inserted, items_inserted)
        """
        
        if start_date is None:
            start_date = datetime.now().date()
        
        total_orders = 0
        total_items = 0
        
        logger.info(f"\n{'='*70}")
        logger.info(f"MULTI-DAY SIMULATION: {num_days} days starting {start_date}")
        logger.info(f"{'='*70}\n")
        
        for day_offset in range(num_days):
            current_date = start_date - timedelta(days=day_offset)
            orders_inserted, items_inserted = self.simulate_and_insert_day(current_date)
            
            total_orders += orders_inserted
            total_items += items_inserted
        
        logger.info(f"\n{'='*70}")
        logger.info(f"MULTI-DAY SUMMARY")
        logger.info(f"{'='*70}")
        logger.info(f"Total Orders Inserted: {total_orders:,}")
        logger.info(f"Total Items Inserted: {total_items:,}")
        logger.info(f"Days Processed: {num_days}")
        logger.info(f"{'='*70}\n")
        
        return total_orders, total_items
    
    def get_database_summary(self):
        """Get summary of data in database"""
        
        logger.info("\n[INFO] Fetching database summary...")
        
        try:
            order_count = self.db_manager.get_order_count()
            
            logger.info(f"{'='*70}")
            logger.info(f"DATABASE SUMMARY")
            logger.info(f"{'='*70}")
            logger.info(f"Total Orders: {order_count:,}")
            logger.info(f"Database: {self.db_manager.db.DATABASE}")
            logger.info(f"Host: {self.db_manager.db.HOST}:{self.db_manager.db.PORT}")
            logger.info(f"{'='*70}\n")
            
            return order_count
        
        except Exception as err:
            logger.error(f"[ERROR] Failed to get database summary: {err}")
            return 0

# MAIN EXECUTION
if __name__ == "__main__":
    print("=" * 70)
    print("FLIPKART-STYLE SIMULATOR WITH DATABASE INTEGRATION")
    print("=" * 70)
    
    try:
        # Initialize
        sim = SimulatorWithDatabase()
        
        # Load master data (one-time setup)
        print("\n[INFO] Would you like to load master data? (products, cities, customers)")
        print("       This is only needed once during setup.")
        response = input("Load master data? (yes/no): ").lower().strip()
        
        if response in ['yes', 'y']:
            sim.load_master_data()
        
        # Simulate today and insert
        print("\n[INFO] Simulating today's sales and inserting into database...")
        orders, items = sim.simulate_and_insert_day()
        
        # Show database summary
        sim.get_database_summary()
        
        print("\n[SUCCESS] Simulation and database insertion complete!")
        print("[NEXT] You can run this script daily to generate new sales data")
    
    except Exception as err:
        print(f"\n[ERROR] {err}")
        sys.exit(1)
