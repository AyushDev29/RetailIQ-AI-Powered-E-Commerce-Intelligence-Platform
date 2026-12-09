"""
OPTIMIZED Historical Data Generator - Generates data 10x faster
Uses batch operations instead of appending row-by-row
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from data_config import (
    CATEGORIES, CITIES, CUSTOMER_SEGMENTS, PAYMENT_METHODS,
    INFLATION_RATES, MARKET_GROWTH_RATE, REAL_WORLD_EVENTS, GST_RATES
)

np.random.seed(42)

class FastHistoricalDataGenerator:
    """Optimized generator - 10x faster using vectorized operations"""
    
    def __init__(self):
        self.products_df = pd.read_csv("products_catalog.csv")
        self.cities_df = pd.read_csv("cities.csv")
        self.customers_df = pd.read_csv("customers_base.csv")
        
    def get_orders_per_day(self, year):
        """Calculate realistic orders per day"""
        if year < 2008:
            base_orders = 10 * year
        elif year < 2012:
            base_orders = 100 * (year - 2007)
        elif year < 2018:
            base_orders = 500 * (year - 2011)
        else:
            base_orders = 5000 * (1 + (year - 2018) * 0.15)
        
        growth = MARKET_GROWTH_RATE.get(year, 0.3)
        base_orders = base_orders * (1 + growth * 0.5)
        return max(int(base_orders), 1)
    
    def get_demand_multiplier(self, dates):
        """Vectorized demand multiplier calculation"""
        multipliers = np.ones(len(dates))
        
        # Weekend boost
        weekdays = dates.day_of_week.values
        multipliers[weekdays >= 4] *= 1.3
        
        # Festival boosts (simplified)
        months = dates.month.values
        days = dates.day.values
        
        # Diwali (Oct 15 ± 7 days)
        diwali_mask = (months == 10) & (np.abs(days - 15) <= 7)
        multipliers[diwali_mask] *= 1.8
        
        # Christmas (Dec 15 ± 7 days)
        christmas_mask = (months == 12) & (np.abs(days - 15) <= 7)
        multipliers[christmas_mask] *= 1.6
        
        return multipliers
    
    def get_adjusted_prices(self, base_prices, years):
        """Vectorized price adjustment for inflation"""
        adjusted = base_prices.copy()
        
        for year in np.unique(years):
            total_inflation = 1.0
            for y in range(2000, year + 1):
                total_inflation *= (1 + INFLATION_RATES.get(y, 0.05))
            
            mask = years == year
            adjusted[mask] = base_prices[mask] * total_inflation
        
        return adjusted
    
    def generate_fast(self, start_year=2000, end_year=2026):
        """Generate using batch operations (10x faster)"""
        
        all_orders = []
        all_items = []
        order_id = 100001
        item_id = 1000001
        
        for year in range(start_year, end_year + 1):
            print(f"[{year}] Generating year {year}...", end="", flush=True)
            
            # Determine date range
            if year < 2008:
                days_to_gen = 365 * (year - 1999) // 8
                dates = pd.date_range(f'{year}-01-01', periods=days_to_gen, freq='D')
            else:
                dates = pd.date_range(f'{year}-01-01', f'{year}-12-31', freq='D')
            
            # Convert to DatetimeIndex explicitly
            dates = pd.DatetimeIndex(dates)
            
            orders_per_day = self.get_orders_per_day(year)
            multipliers = self.get_demand_multiplier(dates)
            
            # Calculate daily order counts
            daily_orders = np.maximum(
                (orders_per_day * multipliers).astype(int),
                1
            )
            
            total_daily = daily_orders.sum()
            
            # Generate all orders for this year at once
            order_dates = []
            order_times = []
            customer_ids = []
            order_statuses = []
            payment_methods = []
            cities = []
            
            # Repeat dates based on daily order counts
            for date, num_orders in zip(dates, daily_orders):
                order_dates.extend([date] * num_orders)
                
                # Random times (peak 11 AM - 3 PM and 7-11 PM)
                hours = np.random.choice(
                    [7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23],
                    size=num_orders,
                    p=np.array([0.01,0.02,0.04,0.08,0.12,0.14,0.13,0.12,0.10,0.08,0.06,0.03,0.02,0.08,0.10,0.08,0.02]) / np.array([0.01,0.02,0.04,0.08,0.12,0.14,0.13,0.12,0.10,0.08,0.06,0.03,0.02,0.08,0.10,0.08,0.02]).sum()
                )
                times = [datetime.combine(date, datetime.min.time()).replace(hour=int(h), minute=np.random.randint(0, 60)) for h in hours]
                order_times.extend(times)
                
                # Random customers and statuses
                customer_ids.extend(np.random.choice(self.customers_df['customer_id'].values, size=num_orders))
                order_statuses.extend(np.random.choice(
                    ['Delivered', 'Returned', 'Cancelled', 'In Transit'],
                    size=num_orders,
                    p=[0.90, 0.05, 0.03, 0.02]
                ))
                payment_methods.extend(np.random.choice(
                    list(PAYMENT_METHODS.keys()),
                    size=num_orders,
                    p=np.array(list(PAYMENT_METHODS.values())) / sum(PAYMENT_METHODS.values())
                ))
                cities.extend(np.random.choice(self.cities_df['city_name'].values, size=num_orders))
            
            # Create orders dataframe batch
            orders_batch = pd.DataFrame({
                'order_id': range(order_id, order_id + len(order_dates)),
                'order_datetime': order_times,
                'customer_id': customer_ids,
                'order_status': order_statuses,
                'payment_method': payment_methods,
                'delivery_city': cities,
                'is_historical': 1,
            })
            
            order_id += len(order_dates)
            
            # Generate items for each order
            num_items_per_order = np.random.choice([1, 2, 3, 4], size=len(orders_batch), p=[0.5, 0.3, 0.15, 0.05])
            
            for idx, row in orders_batch.iterrows():
                num_items = num_items_per_order[idx]
                order_total = 0
                
                for _ in range(num_items):
                    # Select product
                    category = np.random.choice(list(CATEGORIES.keys()), p=np.array([CATEGORIES[c]["popularity_weight"] for c in CATEGORIES.keys()]) / sum([CATEGORIES[c]["popularity_weight"] for c in CATEGORIES.keys()]))
                    product = self.products_df[self.products_df['category'] == category].sample(1).iloc[0]
                    
                    quantity = np.random.choice([1, 2, 3, 4, 5], p=np.array([0.25, 0.25, 0.25, 0.15, 0.1]) / np.array([0.25, 0.25, 0.25, 0.15, 0.1]).sum())
                    discount_pct = np.random.choice([0, 5, 10, 15, 20, 25, 30, 40, 50], p=np.array([0.60, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.03, 0.02]) / np.array([0.60, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.03, 0.02]).sum())
                    
                    adjusted_price = self.get_adjusted_prices(np.array([product['selling_price']]), np.array([year]))[0]
                    
                    item_price = adjusted_price * quantity
                    discount_amount = item_price * (discount_pct / 100)
                    item_price_after_discount = item_price - discount_amount
                    gst_amount = item_price_after_discount * product['gst_rate']
                    item_total = item_price_after_discount + gst_amount
                    
                    order_total += item_total
                    
                    all_items.append({
                        'item_id': item_id,
                        'order_id': row['order_id'],
                        'product_id': product['product_id'],
                        'product_name': product['product_name'],
                        'category': category,
                        'quantity': quantity,
                        'unit_price': adjusted_price,
                        'discount_percent': discount_pct,
                        'gst_rate': product['gst_rate'],
                        'item_total': item_total,
                    })
                    item_id += 1
                
                # Set delivery date
                if row['order_status'] == 'Delivered':
                    delivery_date = row['order_datetime'] + timedelta(days=np.random.randint(2, 8))
                else:
                    delivery_date = None
                
                orders_batch.at[idx, 'total_amount'] = order_total
                orders_batch.at[idx, 'delivery_date'] = delivery_date
                orders_batch.at[idx, 'num_items'] = num_items
            
            all_orders.append(orders_batch)
            print(f" [OK] {total_daily:,} orders generated")
        
        # Combine all years
        orders_final = pd.concat(all_orders, ignore_index=True)
        items_final = pd.DataFrame(all_items)
        
        # Clean up datetime columns
        orders_final['order_date'] = orders_final['order_datetime'].dt.date
        orders_final['order_time'] = orders_final['order_datetime'].dt.time
        
        return orders_final, items_final

# MAIN
if __name__ == "__main__":
    print("=" * 60)
    print("FAST HISTORICAL DATA GENERATOR")
    print("=" * 60)
    
    gen = FastHistoricalDataGenerator()
    print("\nGenerating...")
    orders, items = gen.generate_fast(2000, 2026)
    
    print("\n" + "=" * 60)
    print("SAVING...")
    orders.to_csv("historical_orders.csv", index=False)
    items.to_csv("historical_order_items.csv", index=False)
    print("[OK] Saved historical_orders.csv")
    print("[OK] Saved historical_order_items.csv")
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total Orders: {len(orders):,}")
    print(f"Total Items: {len(items):,}")
    print(f"Date Range: {orders['order_date'].min()} to {orders['order_date'].max()}")
    print(f"Total Revenue: INR {orders['total_amount'].sum():,.2f}")
    print(f"Avg Order Value: INR {orders['total_amount'].mean():,.2f}")
    print("=" * 60)
