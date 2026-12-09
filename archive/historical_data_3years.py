"""
Generate realistic historical data for last 3 years (2024-Dec 2026)
Much faster and practical for immediate use
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from data_config import (
    CATEGORIES, PAYMENT_METHODS, REAL_WORLD_EVENTS, GST_RATES
)

np.random.seed(42)

class ThreeYearDataGenerator:
    """Generate 2024-2026 realistic e-commerce data - Fast"""
    
    def __init__(self):
        self.products_df = pd.read_csv("products_catalog.csv")
        self.cities_df = pd.read_csv("cities.csv")
        self.customers_df = pd.read_csv("customers_base.csv")
        
    def generate(self):
        """Generate 3 years of data (2024-2026)"""
        
        all_orders = []
        all_items = []
        order_id = 100001
        item_id = 1000001
        
        # Date range: Jan 1, 2024 to Dec 9, 2026 (today)
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2026, 12, 9)  # Today
        
        current_date = start_date
        day_count = 0
        
        print(f"Generating orders from {start_date.date()} to {end_date.date()}...")
        
        while current_date <= end_date:
            day_count += 1
            
            # Realistic orders per day for mature market (2024-2026)
            # Average: 50,000-70,000 orders per day for large marketplace
            base_orders_per_day = np.random.randint(45000, 75000)
            
            # Demand multiplier based on day of week and festivals
            multiplier = 1.0
            
            # Weekend boost
            if current_date.weekday() >= 4:  # Friday, Saturday, Sunday
                multiplier *= 1.4
            
            # Festival boosts
            month, day = current_date.month, current_date.day
            
            # Diwali (Oct 15 ± 7 days) - Major festival
            if month == 10 and 8 <= day <= 22:
                multiplier *= 1.9
            
            # Christmas & New Year (Dec 15 - Jan 5)
            if (month == 12 and day >= 15) or (month == 1 and day <= 5):
                multiplier *= 1.7
            
            # Summer sale (May-Jun)
            if month in [5, 6]:
                multiplier *= 1.3
            
            # Calculate daily orders
            daily_orders = int(base_orders_per_day * multiplier)
            
            # Generate orders for this day
            for _ in range(daily_orders):
                # Random time (peak 11 AM - 3 PM and 7-11 PM)
                hour_weights = {
                    7: 0.01, 8: 0.02, 9: 0.04, 10: 0.08,
                    11: 0.12, 12: 0.14, 13: 0.13, 14: 0.12, 15: 0.10,
                    16: 0.08, 17: 0.06, 18: 0.03, 19: 0.02,
                    20: 0.08, 21: 0.10, 22: 0.08, 23: 0.02,
                }
                
                hours = list(hour_weights.keys())
                weights = np.array(list(hour_weights.values()))
                weights = weights / weights.sum()
                hour = np.random.choice(hours, p=weights)
                minute = np.random.randint(0, 60)
                
                order_datetime = current_date.replace(hour=int(hour), minute=minute, second=np.random.randint(0, 60))
                
                # Random customer
                customer = self.customers_df.sample(1).iloc[0]
                
                # Payment method
                payment_methods = list(PAYMENT_METHODS.keys())
                payment_weights = np.array(list(PAYMENT_METHODS.values())) / sum(PAYMENT_METHODS.values())
                payment_method = np.random.choice(payment_methods, p=payment_weights)
                
                # Order status (90% delivered, 5% returned, 3% cancelled, 2% in transit)
                order_status = np.random.choice(
                    ['Delivered', 'Returned', 'Cancelled', 'In Transit'],
                    p=[0.90, 0.05, 0.03, 0.02]
                )
                
                # Delivery date
                if order_status == 'Delivered':
                    delivery_date = order_datetime + timedelta(days=np.random.randint(2, 8))
                else:
                    delivery_date = None
                
                # Generate items for this order (1-3 items typically)
                num_items = np.random.choice([1, 2, 3, 4], p=[0.5, 0.3, 0.15, 0.05])
                order_total = 0
                
                for _ in range(num_items):
                    # Select product
                    categories = list(CATEGORIES.keys())
                    category_weights = np.array([CATEGORIES[c]["popularity_weight"] for c in categories])
                    category_weights = category_weights / category_weights.sum()
                    category = np.random.choice(categories, p=category_weights)
                    
                    product = self.products_df[self.products_df['category'] == category].sample(1).iloc[0]
                    
                    # Quantity
                    quantity = np.random.choice([1, 2, 3, 4, 5], p=[0.5, 0.25, 0.15, 0.07, 0.03])
                    
                    # Discount
                    discount_pct = np.random.choice(
                        [0, 5, 10, 15, 20, 25, 30, 40, 50],
                        p=np.array([0.60, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.03, 0.02]) / 0.95
                    )
                    
                    # Realistic price variation
                    price_variation = np.random.uniform(0.95, 1.05)  # +/- 5% price variation
                    unit_price = product['selling_price'] * price_variation
                    
                    # Calculate item total
                    item_price = unit_price * quantity
                    discount_amount = item_price * (discount_pct / 100)
                    item_price_after_discount = item_price - discount_amount
                    gst_rate = product['gst_rate']
                    gst_amount = item_price_after_discount * gst_rate
                    item_total = item_price_after_discount + gst_amount
                    
                    order_total += item_total
                    
                    all_items.append({
                        'item_id': item_id,
                        'order_id': order_id,
                        'product_id': product['product_id'],
                        'product_name': product['product_name'],
                        'category': category,
                        'quantity': quantity,
                        'unit_price': unit_price,
                        'discount_percent': discount_pct,
                        'gst_rate': gst_rate,
                        'item_total': item_total,
                    })
                    item_id += 1
                
                all_orders.append({
                    'order_id': order_id,
                    'customer_id': customer['customer_id'],
                    'customer_segment': customer['customer_segment'],
                    'order_datetime': order_datetime,
                    'order_date': order_datetime.date(),
                    'order_time': order_datetime.time(),
                    'total_amount': order_total,
                    'payment_method': payment_method,
                    'order_status': order_status,
                    'delivery_city': customer['city'],
                    'delivery_date': delivery_date.date() if delivery_date else None,
                    'num_items': num_items,
                    'is_historical': 1,
                })
                
                order_id += 1
            
            # Progress indicator
            if day_count % 30 == 0:
                print(f"  [OK] Generated {day_count} days | {len(all_orders):,} orders | {len(all_items):,} items")
            
            current_date += timedelta(days=1)
        
        print(f"\n[COMPLETE] Generated all 3 years")
        return pd.DataFrame(all_orders), pd.DataFrame(all_items)

# MAIN
if __name__ == "__main__":
    print("=" * 70)
    print("GENERATING 3-YEAR HISTORICAL DATA (2024-2026)")
    print("=" * 70)
    
    gen = ThreeYearDataGenerator()
    print("\nStarting generation...")
    
    orders_df, items_df = gen.generate()
    
    print("\n" + "=" * 70)
    print("SAVING TO CSV...")
    print("=" * 70)
    
    orders_df.to_csv("historical_orders.csv", index=False)
    items_df.to_csv("historical_order_items.csv", index=False)
    
    print("[OK] Saved historical_orders.csv")
    print("[OK] Saved historical_order_items.csv")
    
    print("\n" + "=" * 70)
    print("DATA SUMMARY")
    print("=" * 70)
    print(f"\nTotal Orders: {len(orders_df):,}")
    print(f"Total Items Sold: {len(items_df):,}")
    print(f"Date Range: {orders_df['order_date'].min()} to {orders_df['order_date'].max()}")
    
    total_revenue = orders_df['total_amount'].sum()
    print(f"Total Revenue: INR {total_revenue:,.0f}")
    print(f"Average Order Value: INR {orders_df['total_amount'].mean():,.0f}")
    print(f"Average Items per Order: {orders_df['num_items'].mean():.2f}")
    
    print(f"\nOrder Status Distribution:")
    print(orders_df['order_status'].value_counts())
    
    print(f"\nPayment Method Distribution:")
    print(orders_df['payment_method'].value_counts())
    
    print(f"\nTop 5 Categories by Items Sold:")
    print(items_df['category'].value_counts().head(5))
    
    print(f"\nTop 5 Cities by Orders:")
    print(orders_df['delivery_city'].value_counts().head(5))
    
    print(f"\nRevenue by Year:")
    orders_df['year'] = pd.to_datetime(orders_df['order_date']).dt.year
    yearly_revenue = orders_df.groupby('year')['total_amount'].sum()
    for year, revenue in yearly_revenue.items():
        print(f"  {year}: INR {revenue:,.0f}")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] Data generation complete!")
    print("=" * 70)
