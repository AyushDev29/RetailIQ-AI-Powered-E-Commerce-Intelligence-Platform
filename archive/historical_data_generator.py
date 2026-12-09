"""
Generate realistic historical e-commerce data (2000-2026)
Follows real economic patterns, inflation, market growth, and seasonality
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os
import sys

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from data_config import (
    CATEGORIES, CITIES, CUSTOMER_SEGMENTS, PAYMENT_METHODS,
    INFLATION_RATES, MARKET_GROWTH_RATE, REAL_WORLD_EVENTS, GST_RATES
)

np.random.seed(42)
random.seed(42)

class HistoricalDataGenerator:
    """Generate realistic historical Indian e-commerce transactions"""
    
    def __init__(self):
        # Load base data
        self.products_df = pd.read_csv("products_catalog.csv")
        self.cities_df = pd.read_csv("cities.csv")
        self.customers_df = pd.read_csv("customers_base.csv")
        
        # Initialize data storage
        self.orders_list = []
        self.order_items_list = []
        self.order_id_counter = 100001
        self.item_id_counter = 1000001
        
    def get_orders_per_day(self, year):
        """Calculate realistic orders per day for a given year"""
        # E-commerce growth in India
        if year < 2008:
            base_orders = 10 * year  # Very few orders early 2000s
        elif year < 2012:
            base_orders = 100 * (year - 2007)  # Rapid growth
        elif year < 2018:
            base_orders = 500 * (year - 2011)  # Market explosion
        else:
            base_orders = 5000 * (1 + (year - 2018) * 0.15)  # Mature market, steady growth
        
        # Add market growth rate variability
        growth = MARKET_GROWTH_RATE.get(year, 0.3)
        base_orders = base_orders * (1 + growth * 0.5)
        
        return max(int(base_orders), 1)  # At least 1 order per day
    
    def get_demand_multiplier(self, date):
        """Get demand multiplier for specific date (festivals, events)"""
        month = date.month
        day = date.day
        
        multiplier = 1.0
        
        # Weekend boost
        if date.weekday() >= 4:  # Friday, Saturday, Sunday
            multiplier *= 1.3
        
        # Festival and event boosts
        for (event_month, event_day), (event_name, event_mult) in REAL_WORLD_EVENTS.items():
            # Event window: ±7 days
            if event_month == month and abs(day - event_day) <= 7:
                multiplier *= event_mult
                break
        
        return multiplier
    
    def get_adjusted_price(self, base_price, year):
        """Adjust product price based on inflation"""
        total_inflation = 1.0
        for y in range(2000, year + 1):
            total_inflation *= (1 + INFLATION_RATES.get(y, 0.05))
        
        return base_price * total_inflation
    
    def select_customer(self):
        """Randomly select a customer"""
        return self.customers_df.sample(1).iloc[0]
    
    def select_category(self):
        """Select category based on popularity weights"""
        categories = list(CATEGORIES.keys())
        weights = [CATEGORIES[cat]["popularity_weight"] for cat in categories]
        weights = np.array(weights) / sum(weights)
        return np.random.choice(categories, p=weights)
    
    def select_product(self, category):
        """Select a product from a category"""
        category_products = self.products_df[self.products_df['category'] == category]
        return category_products.sample(1).iloc[0]
    
    def get_quantity(self):
        """Generate realistic quantity (from UCI pattern analysis)"""
        rand = np.random.random()
        if rand < 0.25:
            return 1
        elif rand < 0.50:
            return np.random.randint(1, 3)
        elif rand < 0.75:
            return np.random.randint(3, 10)
        else:
            # Rare bulk orders
            return np.random.randint(10, 25)
    
    def get_discount(self):
        """Generate realistic discount percentage"""
        rand = np.random.random()
        if rand < 0.60:
            return 0  # No discount
        elif rand < 0.80:
            return np.random.choice([5, 10, 15])  # Small discounts
        elif rand < 0.95:
            return np.random.choice([20, 25, 30])  # Medium discounts
        else:
            return np.random.choice([40, 50])  # Rare high discounts
    
    def get_payment_method(self):
        """Select payment method based on distribution"""
        methods = list(PAYMENT_METHODS.keys())
        weights = list(PAYMENT_METHODS.values())
        weights = np.array(weights) / sum(weights)
        return np.random.choice(methods, p=weights)
    
    def get_order_status(self):
        """Get realistic order status"""
        rand = np.random.random()
        if rand < 0.90:
            return "Delivered"
        elif rand < 0.95:
            return "Returned"
        elif rand < 0.98:
            return "Cancelled"
        else:
            return "In Transit"
    
    def get_order_time(self, date):
        """Generate realistic order time within a day"""
        # Based on UCI pattern: Peak 11 AM - 3 PM (57%)
        # With added Indian pattern: Evening peak 7-11 PM
        hour_weights = {
            7: 0.01, 8: 0.02, 9: 0.04, 10: 0.08,
            11: 0.12, 12: 0.14, 13: 0.13, 14: 0.12, 15: 0.10,
            16: 0.08, 17: 0.06, 18: 0.03, 19: 0.02,
            20: 0.08, 21: 0.10, 22: 0.08, 23: 0.02,
        }
        
        hours = list(hour_weights.keys())
        weights = np.array(list(hour_weights.values()))
        weights = weights / weights.sum()  # Normalize to sum to 1
        hour = np.random.choice(hours, p=weights)
        minute = np.random.randint(0, 60)
        second = np.random.randint(0, 60)
        
        return date.replace(hour=hour, minute=minute, second=second)
    
    def generate_historical_data(self, start_year=2000, end_year=2026):
        """Generate complete historical dataset"""
        
        total_orders = 0
        total_items = 0
        
        for year in range(start_year, end_year + 1):
            print(f"\n[PROGRESS] Generating data for {year}...")
            
            # For early years with very few orders, reduce data
            if year < 2008:
                days_to_generate = 365 * (year - 1999) // 8  # Only generate sparse days
                date_range = pd.date_range(
                    start=f'{year}-01-01',
                    periods=days_to_generate,
                    freq='D'
                )
            else:
                date_range = pd.date_range(start=f'{year}-01-01', end=f'{year}-12-31', freq='D')
            
            orders_per_day = self.get_orders_per_day(year)
            
            for date in date_range:
                # Adjust orders based on demand multiplier (festivals, etc.)
                daily_orders = int(orders_per_day * self.get_demand_multiplier(date))
                daily_orders = max(daily_orders, 1)
                
                for _ in range(daily_orders):
                    # Generate order
                    order_id = self.order_id_counter
                    self.order_id_counter += 1
                    total_orders += 1
                    
                    customer = self.select_customer()
                    order_time = self.get_order_time(date)
                    payment_method = self.get_payment_method()
                    order_status = self.get_order_status()
                    
                    # Determine delivery date based on status
                    if order_status == "Delivered":
                        delivery_days = np.random.randint(2, 8)
                        delivery_date = order_time + timedelta(days=delivery_days)
                    elif order_status == "In Transit":
                        delivery_date = None  # Still in transit
                    else:
                        delivery_date = None
                    
                    # Generate order items (1-3 items per order typically)
                    num_items = np.random.choice([1, 2, 3, 4], p=[0.5, 0.3, 0.15, 0.05])
                    order_total = 0
                    
                    for item_idx in range(num_items):
                        item_id = self.item_id_counter
                        self.item_id_counter += 1
                        total_items += 1
                        
                        # Select product
                        category = self.select_category()
                        product = self.select_product(category)
                        
                        quantity = self.get_quantity()
                        discount_pct = self.get_discount()
                        
                        # Calculate price with inflation
                        adjusted_price = self.get_adjusted_price(
                            product['selling_price'], 
                            year
                        )
                        
                        # Calculate total
                        item_price = adjusted_price * quantity
                        discount_amount = item_price * (discount_pct / 100)
                        item_price_after_discount = item_price - discount_amount
                        
                        gst_rate = product['gst_rate']
                        gst_amount = item_price_after_discount * gst_rate
                        item_total = item_price_after_discount + gst_amount
                        
                        order_total += item_total
                        
                        self.order_items_list.append({
                            "item_id": item_id,
                            "order_id": order_id,
                            "product_id": product['product_id'],
                            "product_name": product['product_name'],
                            "category": category,
                            "quantity": quantity,
                            "unit_price": adjusted_price,
                            "discount_percent": discount_pct,
                            "gst_rate": gst_rate,
                            "item_total": item_total,
                        })
                    
                    self.orders_list.append({
                        "order_id": order_id,
                        "customer_id": customer['customer_id'],
                        "customer_segment": customer['customer_segment'],
                        "order_date": order_time.date(),
                        "order_time": order_time.time(),
                        "order_datetime": order_time,
                        "total_amount": order_total,
                        "payment_method": payment_method,
                        "order_status": order_status,
                        "delivery_city": customer['city'],
                        "delivery_date": delivery_date.date() if delivery_date else None,
                        "num_items": num_items,
                        "is_historical": 1,  # Flag as historical data
                    })
            
            print(f"   [OK] Generated {len(date_range)} days")
            print(f"   [OK] Total orders so far: {total_orders:,}")
            print(f"   [OK] Total items so far: {total_items:,}")
        
        return True
    
    def save_to_csv(self):
        """Save generated data to CSV"""
        orders_df = pd.DataFrame(self.orders_list)
        items_df = pd.DataFrame(self.order_items_list)
        
        orders_df.to_csv("historical_orders.csv", index=False)
        items_df.to_csv("historical_order_items.csv", index=False)
        
        print("\n[OK] Saved:")
        print("  - historical_orders.csv")
        print("  - historical_order_items.csv")
        
        return orders_df, items_df
    
    def print_summary(self, orders_df, items_df):
        """Print data summary"""
        print("\n" + "=" * 60)
        print("HISTORICAL DATA SUMMARY (2000-2026)")
        print("=" * 60)
        
        print(f"\nTotal Orders: {len(orders_df):,}")
        print(f"Total Items Sold: {len(items_df):,}")
        print(f"Date Range: {orders_df['order_date'].min()} to {orders_df['order_date'].max()}")
        
        total_revenue = orders_df['total_amount'].sum()
        print(f"Total Revenue: INR {total_revenue:,.2f}")
        print(f"Average Order Value: INR {orders_df['total_amount'].mean():,.2f}")
        
        print(f"\nOrder Status Distribution:")
        print(orders_df['order_status'].value_counts())
        
        print(f"\nPayment Method Distribution:")
        print(orders_df['payment_method'].value_counts())
        
        print(f"\nTop 5 Categories by Items Sold:")
        print(items_df['category'].value_counts().head(5))
        
        print(f"\nRevenue by Year (Last 10 years):")
        orders_df['year'] = pd.to_datetime(orders_df['order_date']).dt.year
        yearly_revenue = orders_df.groupby('year')['total_amount'].sum()
        for year, revenue in yearly_revenue.tail(10).items():
            print(f"  {year}: INR {revenue:,.2f}")
        
        print("\n" + "=" * 60)

# MAIN EXECUTION
if __name__ == "__main__":
    print("=" * 60)
    print("GENERATING HISTORICAL DATA (2000-2026)")
    print("=" * 60)
    
    generator = HistoricalDataGenerator()
    
    print("\nStarting data generation...")
    generator.generate_historical_data(start_year=2000, end_year=2026)
    
    print("\nSaving to CSV files...")
    orders_df, items_df = generator.save_to_csv()
    
    print("\nGenerating summary...")
    generator.print_summary(orders_df, items_df)
