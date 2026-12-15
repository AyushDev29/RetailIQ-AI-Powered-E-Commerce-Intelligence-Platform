"""
Live Sales Simulator - Generates realistic daily/hourly e-commerce transactions
Simulates real customer behavior with realistic patterns
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
from config.data_config import (
    CATEGORIES, PAYMENT_METHODS, GST_RATES, REAL_WORLD_EVENTS
)

np.random.seed(42)

class LiveSalesSimulator:
    """
    Generates realistic live e-commerce transactions
    Simulates customer behavior, buying patterns, payment methods, etc.
    """
    
    def __init__(self):
        """Initialize simulator with base data"""
        print("[INIT] Loading base data...")
        
        # Load reference data
        self.products_df = pd.read_csv("../data/products_catalog.csv")
        self.cities_df = pd.read_csv("../data/cities.csv")
        self.customers_df = pd.read_csv("../data/customers_base.csv")
        
        # Initialize counters
        self.order_id_counter = 100001
        self.item_id_counter = 1000001
        
        # Store current day's data
        self.today_orders = []
        self.today_items = []
        
        print(f"[OK] Loaded {len(self.products_df)} products")
        print(f"[OK] Loaded {len(self.cities_df)} cities")
        print(f"[OK] Loaded {len(self.customers_df)} customers")
        
    def get_demand_multiplier(self, current_time):
        """
        Calculate demand multiplier based on:
        - Day of week (weekend boost)
        - Time of day
        - Festivals/events
        """
        multiplier = 1.0
        
        # Weekend boost (Friday 5 PM onwards, Saturday, Sunday)
        if current_time.weekday() >= 4:  # Friday, Saturday, Sunday
            multiplier *= 1.4
        
        # Festival/event boosts
        month, day = current_time.month, current_time.day
        
        # Diwali (Oct 15 ± 7 days)
        if month == 10 and 8 <= day <= 22:
            multiplier *= 1.9
        
        # Christmas & New Year (Dec 15 - Jan 5)
        if (month == 12 and day >= 15) or (month == 1 and day <= 5):
            multiplier *= 1.7
        
        # Summer sale (May-Jun)
        if month in [5, 6]:
            multiplier *= 1.3
        
        return multiplier
    
    def get_hourly_distribution(self, hour):
        """Get order probability for specific hour"""
        # Peak hours: 11 AM-3 PM (business), 7-11 PM (evening)
        hour_weights = {
            7: 0.01, 8: 0.02, 9: 0.04, 10: 0.08,
            11: 0.12, 12: 0.14, 13: 0.13, 14: 0.12, 15: 0.10,
            16: 0.08, 17: 0.06, 18: 0.03, 19: 0.02,
            20: 0.08, 21: 0.10, 22: 0.08, 23: 0.02,
        }
        return hour_weights.get(hour, 0.01)
    
    def select_category(self):
        """Select product category based on popularity"""
        categories = list(CATEGORIES.keys())
        weights = np.array([CATEGORIES[cat]["popularity_weight"] for cat in categories])
        weights = weights / weights.sum()
        return np.random.choice(categories, p=weights)
    
    def select_product(self, category):
        """Select product from category"""
        products = self.products_df[self.products_df['category'] == category]
        if len(products) == 0:
            return None
        return products.sample(1).iloc[0]
    
    def select_customer(self):
        """Select customer"""
        return self.customers_df.sample(1).iloc[0]
    
    def get_quantity(self):
        """Generate realistic quantity (1-5 items per product)"""
        return np.random.choice([1, 2, 3, 4, 5], p=[0.5, 0.25, 0.15, 0.07, 0.03])
    
    def get_discount(self):
        """Generate realistic discount (most orders no discount)"""
        discounts = [0, 5, 10, 15, 20, 25, 30, 40, 50]
        probs = np.array([0.60, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.03, 0.02])
        probs = probs / probs.sum()
        return np.random.choice(discounts, p=probs)
    
    def get_payment_method(self):
        """Select payment method based on distribution"""
        methods = list(PAYMENT_METHODS.keys())
        weights = np.array(list(PAYMENT_METHODS.values())) / sum(PAYMENT_METHODS.values())
        return np.random.choice(methods, p=weights)
    
    def get_order_status(self):
        """Realistic order status distribution"""
        return np.random.choice(
            ['Delivered', 'Returned', 'Cancelled', 'In Transit'],
            p=[0.90, 0.05, 0.03, 0.02]
        )
    
    def generate_single_order(self, order_datetime):
        """Generate a single realistic order"""
        
        order_id = self.order_id_counter
        self.order_id_counter += 1
        
        # Select customer
        customer = self.select_customer()
        
        # Payment and status
        payment_method = self.get_payment_method()
        order_status = self.get_order_status()
        
        # Delivery date
        if order_status == 'Delivered':
            delivery_date = order_datetime + timedelta(days=np.random.randint(2, 8))
        else:
            delivery_date = None
        
        # Generate items (1-4 per order typically)
        num_items = np.random.choice([1, 2, 3, 4], p=[0.5, 0.3, 0.15, 0.05])
        order_total = 0
        order_items = []
        
        for _ in range(num_items):
            item_id = self.item_id_counter
            self.item_id_counter += 1
            
            # Select product
            category = self.select_category()
            product = self.select_product(category)
            
            if product is None:
                continue
            
            quantity = self.get_quantity()
            discount_pct = self.get_discount()
            
            # Price with slight variation
            unit_price = product['selling_price'] * np.random.uniform(0.95, 1.05)
            
            # Calculate totals
            item_price = unit_price * quantity
            discount_amount = item_price * (discount_pct / 100)
            item_price_after_discount = item_price - discount_amount
            
            gst_rate = product['gst_rate']
            gst_amount = item_price_after_discount * gst_rate
            item_total = item_price_after_discount + gst_amount
            
            order_total += item_total
            
            order_items.append({
                'item_id': item_id,
                'order_id': order_id,
                'product_id': product['product_id'],
                'product_name': product['product_name'],
                'category': category,
                'quantity': quantity,
                'unit_price': round(unit_price, 2),
                'discount_percent': discount_pct,
                'gst_rate': gst_rate,
                'item_total': round(item_total, 2),
            })
        
        # Create order
        order = {
            'order_id': order_id,
            'customer_id': customer['customer_id'],
            'customer_segment': customer['customer_segment'],
            'order_datetime': order_datetime,
            'order_date': order_datetime.date(),
            'order_time': order_datetime.time(),
            'total_amount': round(order_total, 2),
            'payment_method': payment_method,
            'order_status': order_status,
            'delivery_city': customer['city'],
            'delivery_date': delivery_date.date() if delivery_date else None,
            'num_items': len(order_items),
            'is_simulated': 1,
            'is_historical': 0,
        }
        
        self.today_orders.append(order)
        self.today_items.extend(order_items)
        
        return order, order_items
    
    def simulate_hour(self, current_datetime):
        """
        Simulate all orders for a specific hour
        Returns: number of orders generated
        """
        
        # Base orders per hour: ~2500-2800 (60K+ per day)
        base_orders_per_hour = np.random.randint(2000, 3500)
        
        # Apply hour-specific distribution
        hour_weight = self.get_hourly_distribution(current_datetime.hour)
        hour_multiplier = (hour_weight / 0.14) if hour_weight > 0 else 0  # 0.14 is max weight
        
        # Apply daily demand multiplier
        daily_multiplier = self.get_demand_multiplier(current_datetime)
        
        # Calculate orders for this hour
        orders_this_hour = max(
            int(base_orders_per_hour * hour_multiplier * daily_multiplier),
            0
        )
        
        # Generate each order
        for _ in range(orders_this_hour):
            # Randomize within the hour
            minute = np.random.randint(0, 60)
            second = np.random.randint(0, 60)
            order_time = current_datetime.replace(minute=minute, second=second)
            
            self.generate_single_order(order_time)
        
        return orders_this_hour
    
    def simulate_day(self, simulation_date=None):
        """
        Simulate full day of sales (24 hours)
        """
        if simulation_date is None:
            simulation_date = datetime.now().date()
        
        print(f"\n{'='*70}")
        print(f"SIMULATING: {simulation_date}")
        print(f"{'='*70}")
        
        self.today_orders = []
        self.today_items = []
        total_orders = 0
        total_revenue = 0
        
        # Simulate each hour
        for hour in range(0, 24):
            current_datetime = datetime.combine(simulation_date, datetime.min.time()).replace(hour=hour)
            
            orders_this_hour = self.simulate_hour(current_datetime)
            total_orders += orders_this_hour
            
            if orders_this_hour > 0:
                print(f"  Hour {hour:02d}:00 -> {orders_this_hour:6,} orders", flush=True)
        
        # Calculate stats
        if len(self.today_orders) > 0:
            orders_df = pd.DataFrame(self.today_orders)
            total_revenue = orders_df['total_amount'].sum()
            avg_order = orders_df['total_amount'].mean()
            
            print(f"\n{'='*70}")
            print(f"DAY SUMMARY")
            print(f"{'='*70}")
            print(f"Total Orders: {len(self.today_orders):,}")
            print(f"Total Items: {len(self.today_items):,}")
            print(f"Total Revenue: INR {total_revenue:,.0f}")
            print(f"Average Order Value: INR {avg_order:,.0f}")
            print(f"Avg Items per Order: {orders_df['num_items'].mean():.2f}")
            
            print(f"\nPayment Method Distribution:")
            print(orders_df['payment_method'].value_counts().head(5))
            
            print(f"\nOrder Status Distribution:")
            print(orders_df['order_status'].value_counts())
        
        return pd.DataFrame(self.today_orders), pd.DataFrame(self.today_items)
    
    def save_to_csv(self, date_str=None):
        """Save today's orders and items to CSV"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        if len(self.today_orders) == 0:
            print("[ERROR] No orders to save")
            return False
        
        orders_df = pd.DataFrame(self.today_orders)
        items_df = pd.DataFrame(self.today_items)
        
        # Save to output folder
        orders_path = f"../output/daily_sales/{date_str}_orders.csv"
        items_path = f"../output/daily_sales/{date_str}_items.csv"
        
        # Create directory if needed
        os.makedirs("../output/daily_sales", exist_ok=True)
        
        orders_df.to_csv(orders_path, index=False)
        items_df.to_csv(items_path, index=False)
        
        print(f"[SAVED] {orders_path}")
        print(f"[SAVED] {items_path}")
        
        return True

# MAIN EXECUTION
if __name__ == "__main__":
    print("=" * 70)
    print("FLIPKART-STYLE LIVE SALES SIMULATOR")
    print("=" * 70)
    
    # Initialize simulator
    simulator = LiveSalesSimulator()
    
    # Simulate today (Dec 9, 2026)
    today = datetime.now().date()
    orders_df, items_df = simulator.simulate_day(today)
    
    # Save to CSV
    simulator.save_to_csv(today.strftime("%Y-%m-%d"))
    
    print(f"\n[SUCCESS] Simulation complete!")
    print(f"[NEXT] Connect to SQL database and insert data continuously")
