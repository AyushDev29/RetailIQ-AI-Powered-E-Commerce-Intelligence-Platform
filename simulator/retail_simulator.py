"""
RetailIQ Unified Data Simulator
Generates realistic e-commerce data with RANDOM REALISTIC BEHAVIOR
Mimics real-world Flipkart/Amazon with daily variance

Key Features:
- Random hourly variance (±20-30% daily fluctuation)
- Realistic customer behavior with variability
- Peak hours: 11AM-3PM, 7-11PM (but shifts daily)
- NO weekend boost (e-commerce runs 24/7)
- Holiday spikes (variable, 5% chance)
- Realistic product popularity (weighted but random)
- Real payment method distribution (varies daily)
- Realistic order status distribution (varies daily)
- Stochastic demand patterns (mimics real behavior)
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RetailSimulator:
    """
    Unified simulator that generates realistic RANDOM e-commerce data
    with real-world behavior patterns (but daily variance)
    """
    
    def __init__(self):
        """Initialize with realistic behavior templates"""
        logger.info("[INIT] Initializing Retail Simulator...")
        
        # Load reference data - use absolute path from project root
        base_dir = os.path.join(os.path.dirname(__file__), '..')
        products_path = os.path.join(base_dir, 'data', 'products_catalog.csv')
        cities_path = os.path.join(base_dir, 'data', 'cities.csv')
        
        self.products_df = pd.read_csv(products_path)
        self.cities_df = pd.read_csv(cities_path)
        
        logger.info(f"[OK] Loaded {len(self.products_df)} products")
        logger.info(f"[OK] Loaded {len(self.cities_df)} cities")
        
        # Base patterns (templates, but with daily random variance)
        self.hourly_base_distribution = self._get_hourly_base_pattern()
        self.payment_methods = self._get_payment_method_distribution()
        self.order_statuses = self._get_order_status_distribution()
        self.customer_segments = ['Student', 'Working Professional', 'Housewife', 'Retired Person', 'Business Owner']
        
        logger.info("[OK] Retail Simulator initialized with realistic behavior")
    
    def _get_hourly_base_pattern(self):
        """
        Base hourly distribution (realistic template)
        Will be randomized daily with ±20-30% variance per hour
        """
        return {
            0: 0.008,   # Night (varies ±25%)
            1: 0.006,
            2: 0.007,
            3: 0.005,
            4: 0.006,
            5: 0.008,
            6: 0.009,
            7: 0.010,
            8: 0.015,
            9: 0.030,
            10: 0.085,
            11: 0.110,  # Peak 1 (varies ±20%)
            12: 0.125,
            13: 0.120,
            14: 0.110,
            15: 0.095,
            16: 0.070,
            17: 0.045,
            18: 0.035,
            19: 0.020,
            20: 0.080,  # Peak 2 (varies ±20%)
            21: 0.100,
            22: 0.090,
            23: 0.015,
        }
    
    def _get_payment_method_distribution(self):
        """Random payment method distribution (realistic ranges)"""
        # Base distribution with variance
        return {
            'UPI': (0.30, 0.40),              # 30-40% UPI (varies daily)
            'Debit Card': (0.18, 0.26),       # 18-26% Debit
            'Wallet': (0.15, 0.22),           # 15-22% Wallet
            'Credit Card': (0.15, 0.22),      # 15-22% Credit
            'Net Banking': (0.05, 0.10),      # 5-10% Net Banking
        }
    
    def _get_order_status_distribution(self):
        """Random order status distribution (realistic ranges)"""
        return {
            'Delivered': (0.85, 0.95),        # 85-95% delivery rate varies
            'In Transit': (0.02, 0.05),       # 2-5% in transit
            'Returned': (0.03, 0.08),         # 3-8% returns vary
            'Cancelled': (0.01, 0.04),        # 1-4% cancellations
        }
    
    def _get_random_hourly_distribution(self, base_distribution, date_seed, variance=0.25):
        """
        Create UNIQUE random hourly distribution for each date
        Uses date as seed so same date = same pattern, different dates = different patterns
        """
        # Use date as seed for reproducibility per date, uniqueness across dates
        np.random.seed(int(date_seed.strftime("%Y%m%d")))
        
        randomized = {}
        for hour, base_value in base_distribution.items():
            # Random variance: ±variance%
            variance_factor = np.random.uniform(1 - variance, 1 + variance)
            randomized[hour] = base_value * variance_factor
        
        # Normalize to sum to 1
        total = sum(randomized.values())
        randomized = {h: v/total for h, v in randomized.items()}
        
        return randomized
    
    def _get_random_payment_distribution(self, date_seed):
        """Random payment method distribution - UNIQUE per date"""
        np.random.seed(int(date_seed.strftime("%Y%m%d")) + 1)
        
        payment_dist = {}
        for method, (min_val, max_val) in self.payment_methods.items():
            payment_dist[method] = np.random.uniform(min_val, max_val)
        
        # Normalize
        total = sum(payment_dist.values())
        return {m: v/total for m, v in payment_dist.items()}
    
    def _get_random_status_distribution(self, date_seed):
        """Random order status distribution - UNIQUE per date"""
        np.random.seed(int(date_seed.strftime("%Y%m%d")) + 2)
        
        status_dist = {}
        for status, (min_val, max_val) in self.order_statuses.items():
            status_dist[status] = np.random.uniform(min_val, max_val)
        
        # Normalize
        total = sum(status_dist.values())
        return {s: v/total for s, v in status_dist.items()}
    
    def generate_day(self, simulation_date=None):
        """
        Generate ONE full day of sales with UNIQUE RANDOM data PER DATE
        Uses date as seed so:
        - Same date = reproducible data
        - Different dates = completely different data
        
        Args:
            simulation_date: Date to simulate (default: today)
            
        Returns:
            (orders_df, items_df)
        """
        
        if simulation_date is None:
            simulation_date = datetime.now().date()
        
        logger.info("\n" + "=" * 70)
        logger.info(f"SIMULATING: {simulation_date}")
        logger.info("=" * 70)
        
        # Set seed based on date for unique-per-date randomness
        date_seed = int(simulation_date.strftime("%Y%m%d"))
        np.random.seed(date_seed)
        
        # BASE orders for a typical day
        # Real-world: 25,000-50,000 orders/day on Indian e-commerce
        # E-commerce runs 24/7, so EVERY day is same (no weekend boost)
        base_orders_per_day = 32000
        
        # Random daily variance: ±15% (but no day-of-week effect)
        daily_variance = np.random.uniform(0.85, 1.15)
        
        # NO day-of-week boost (e-commerce runs same every day)
        day_of_week = simulation_date.weekday()
        
        # Random holiday spike (5% chance of 1.3x multiplier)
        # This is ONLY for special occasions (Diwali, New Year, etc.)
        holiday_spike = np.random.choice([1.0, 1.3], p=[0.95, 0.05])
        
        total_orders_today = int(base_orders_per_day * daily_variance * holiday_spike)
        
        # Generate UNIQUE random distributions for this date
        hourly_distribution = self._get_random_hourly_distribution(self.hourly_base_distribution, simulation_date)
        payment_distribution = self._get_random_payment_distribution(simulation_date)
        status_distribution = self._get_random_status_distribution(simulation_date)
        
        logger.info(f"[INFO] Day: {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][day_of_week]}")
        logger.info(f"[INFO] Daily variance: {daily_variance:.2f}x")
        logger.info(f"[INFO] Holiday spike: {holiday_spike:.2f}x")
        logger.info(f"[INFO] Total orders today: {total_orders_today:,}")
        
        # Generate orders
        orders = []
        items = []
        order_id_counter = int(simulation_date.strftime("%Y%m%d") + "0001")
        item_id_counter = int(simulation_date.strftime("%Y%m%d") + "00001")
        
        for hour in range(24):
            # Randomize within this hour's distribution
            np.random.seed(date_seed + hour)
            
            orders_this_hour = int(total_orders_today * hourly_distribution[hour])
            
            logger.info(f"  Hour {hour:02d}:00 → {orders_this_hour:>5,} orders")
            
            # Generate orders for this hour
            for order_num in range(orders_this_hour):
                # Reset seed for each order (ensures uniqueness within hour)
                np.random.seed(date_seed + hour + order_num)
                
                # Random product selection (weighted by popularity)
                product = self.products_df.sample(weights='category_weight').iloc[0]
                
                # Random city selection (weighted by population)
                city = self.cities_df.sample(weights='population_weight').iloc[0]
                
                # Order timing (random minute/second within hour)
                order_time = f"{hour:02d}:{np.random.randint(0, 60):02d}:{np.random.randint(0, 60):02d}"
                order_datetime = datetime.combine(simulation_date, datetime.strptime(order_time, "%H:%M:%S").time())
                
                # Customer (random, realistic pool)
                customer_id = 10000 + np.random.randint(1, 50001)
                customer_segment = np.random.choice(self.customer_segments)
                
                # Order value (random but realistic)
                quantity = np.random.choice([1, 2, 3, 4], p=[0.6, 0.25, 0.1, 0.05])
                unit_price = float(product['selling_price'])
                
                # Discount (random, realistic)
                discount = np.random.choice(
                    [0, 5, 10, 15, 20, 25, 30],
                    p=[0.3, 0.25, 0.2, 0.15, 0.07, 0.02, 0.01]
                )
                
                item_total = unit_price * quantity * (1 - discount/100)
                gst = float(product['gst_rate'])
                total_amount = item_total * (1 + gst/100)
                
                # Payment method (today's random distribution)
                payment_method = np.random.choice(
                    list(payment_distribution.keys()),
                    p=list(payment_distribution.values())
                )
                
                # Order status (today's random distribution)
                order_status = np.random.choice(
                    list(status_distribution.keys()),
                    p=list(status_distribution.values())
                )
                
                # Delivery (2-5 days after order, random)
                delivery_days = np.random.randint(2, 6)
                delivery_date = simulation_date + timedelta(days=delivery_days)
                
                # Create order record with PROPER DATE
                order = {
                    'order_id': order_id_counter,
                    'customer_id': customer_id,
                    'customer_segment': customer_segment,
                    'order_datetime': order_datetime,
                    'order_date': simulation_date,  # CORRECT DATE
                    'order_time': order_time,
                    'total_amount': total_amount,
                    'payment_method': payment_method,
                    'order_status': order_status,
                    'delivery_city': city['city_name'],
                    'delivery_date': delivery_date,
                    'num_items': quantity,
                    'is_simulated': 1,
                    'is_historical': 0
                }
                orders.append(order)
                
                # Create item record with PROPER DATE reference
                item = {
                    'item_id': item_id_counter,
                    'order_id': order_id_counter,
                    'product_id': int(product['product_id']),
                    'product_name': product['product_name'],
                    'category': product['category'],
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'discount_percent': discount,
                    'gst_rate': gst,
                    'item_total': item_total
                }
                items.append(item)
                
                order_id_counter += 1
                item_id_counter += 1
        
        # Create DataFrames
        orders_df = pd.DataFrame(orders)
        items_df = pd.DataFrame(items)
        
        # Summary
        logger.info("\n" + "=" * 70)
        logger.info("SIMULATION SUMMARY")
        logger.info("=" * 70)
        logger.info(f"Total Orders: {len(orders_df):,}")
        logger.info(f"Total Items: {len(items_df):,}")
        logger.info(f"Date range: {orders_df['order_date'].min()} to {orders_df['order_date'].max()}")
        logger.info(f"Total Revenue: {orders_df['total_amount'].sum():,.0f} INR")
        logger.info(f"Avg Order Value: {orders_df['total_amount'].mean():,.0f} INR")
        logger.info(f"Most popular payment: {orders_df['payment_method'].value_counts().index[0]}")
        logger.info("=" * 70)
        
        return orders_df, items_df
    
    def save_to_csv(self, orders_df, items_df, date):
        """Save generated data to CSV files"""
        orders_df.to_csv(f'output/daily_sales/{date}_orders.csv', index=False)
        items_df.to_csv(f'output/daily_sales/{date}_items.csv', index=False)
        logger.info(f"[OK] Saved to output/daily_sales/{date}_*")

# MAIN
if __name__ == "__main__":
    simulator = RetailSimulator()
    
    # Generate today
    today = datetime.now().date()
    orders_df, items_df = simulator.generate_day(today)
    
    # Save
    simulator.save_to_csv(orders_df, items_df, today)
