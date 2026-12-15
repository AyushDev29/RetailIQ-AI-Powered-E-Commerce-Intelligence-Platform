"""
Automated Daily Scheduler
Runs the simulator automatically every day and inserts data into database
Can be run as a background service
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import schedule
import time
import logging
from datetime import datetime, timedelta
from simulator_with_db import SimulatorWithDatabase

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('../output/scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DailyScheduler:
    """Manages automated daily simulation and database insertion"""
    
    def __init__(self):
        """Initialize scheduler"""
        logger.info("=" * 70)
        logger.info("INITIALIZING DAILY SCHEDULER")
        logger.info("=" * 70)
        
        try:
            self.simulator = SimulatorWithDatabase()
            self.master_data_loaded = False
            logger.info("[OK] Scheduler initialized successfully")
        except Exception as err:
            logger.error(f"[ERROR] Failed to initialize scheduler: {err}")
            raise
    
    def daily_job(self):
        """Job that runs every day"""
        
        logger.info("\n" + "=" * 70)
        logger.info(f"SCHEDULED JOB EXECUTING: {datetime.now()}")
        logger.info("=" * 70)
        
        try:
            # Get today's date
            today = datetime.now().date()
            
            # Simulate and insert today's data
            logger.info(f"[INFO] Simulating {today}...")
            orders_inserted, items_inserted = self.simulator.simulate_and_insert_day(today)
            
            if orders_inserted > 0:
                logger.info(f"[SUCCESS] {orders_inserted:,} orders and {items_inserted:,} items inserted")
            else:
                logger.warning(f"[WARN] No data inserted")
            
            # Get database summary
            order_count = self.simulator.get_database_summary()
            
            logger.info(f"[INFO] Job completed successfully at {datetime.now()}")
        
        except Exception as err:
            logger.error(f"[ERROR] Job execution failed: {err}")
    
    def startup_job(self):
        """Job that runs once at startup"""
        
        logger.info("\n" + "=" * 70)
        logger.info("STARTUP ROUTINE")
        logger.info("=" * 70)
        
        try:
            # Load master data if not already loaded
            if not self.master_data_loaded:
                logger.info("[INFO] Loading master data...")
                if self.simulator.load_master_data():
                    self.master_data_loaded = True
                    logger.info("[OK] Master data loaded")
                else:
                    logger.warning("[WARN] Master data may already be loaded")
            
            # Simulate previous day if no data exists
            order_count = self.simulator.db_manager.get_order_count()
            if order_count == 0:
                logger.info("[INFO] No orders in database. Simulating sample day...")
                self.simulator.simulate_and_insert_day(datetime.now().date() - timedelta(days=1))
            else:
                logger.info(f"[OK] Database has {order_count:,} orders")
        
        except Exception as err:
            logger.error(f"[ERROR] Startup routine failed: {err}")
    
    def schedule_jobs(self, run_time="00:00"):
        """
        Schedule jobs
        
        Args:
            run_time: Time to run daily job (HH:MM format, default "00:00" = midnight)
        """
        
        logger.info("\n" + "=" * 70)
        logger.info("SCHEDULING JOBS")
        logger.info("=" * 70)
        
        # Run daily job at specified time
        schedule.every().day.at(run_time).do(self.daily_job)
        logger.info(f"[OK] Daily job scheduled for {run_time}")
        
        # Also run immediately on startup
        schedule.every().hour.at(":00").do(self.daily_job)  # Hourly as option
        logger.info(f"[OK] Fallback hourly job scheduled")
        
        logger.info("[OK] All jobs scheduled")
    
    def run_continuous(self, run_time="00:00"):
        """
        Run scheduler continuously (blocking)
        
        Args:
            run_time: Time to run daily job
        """
        
        logger.info("\n" + "=" * 70)
        logger.info("STARTING CONTINUOUS SCHEDULER")
        logger.info("=" * 70)
        
        # Startup routine
        self.startup_job()
        
        # Schedule jobs
        self.schedule_jobs(run_time)
        
        logger.info(f"\n[INFO] Scheduler running. Press Ctrl+C to stop.")
        logger.info(f"[INFO] Next job at: {run_time}")
        logger.info("=" * 70 + "\n")
        
        # Keep running
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        except KeyboardInterrupt:
            logger.info("\n[INFO] Scheduler stopped by user")
        except Exception as err:
            logger.error(f"[ERROR] Scheduler error: {err}")
        finally:
            logger.info("[INFO] Scheduler shutdown complete")

# MAIN
if __name__ == "__main__":
    
    print("=" * 70)
    print("E-COMMERCE SALES SIMULATOR - DAILY SCHEDULER")
    print("=" * 70)
    
    scheduler = DailyScheduler()
    
    # You can customize the run time here
    # Format: "HH:MM" (24-hour format)
    # Examples: "00:00" (midnight), "02:00" (2 AM), "12:00" (noon)
    
    scheduler.run_continuous(run_time="00:00")
