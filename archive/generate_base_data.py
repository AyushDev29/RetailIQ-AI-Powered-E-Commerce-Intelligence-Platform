"""
Generate base Indian customer database and product catalog
"""

import pandas as pd
import numpy as np
from datetime import datetime
import random
from data_config import (
    CATEGORIES, CITIES, CUSTOMER_SEGMENTS, PAYMENT_METHODS,
    INFLATION_RATES, MARKET_GROWTH_RATE, REAL_WORLD_EVENTS, GST_RATES
)

np.random.seed(42)
random.seed(42)

class IndianRetailDataGenerator:
    """Generate realistic Indian retail data"""
    
    def __init__(self):
        self.products_df = None
        self.customers_df = None
        self.cities_df = None
        
    def generate_products_catalog(self):
        """Generate realistic Indian product catalog"""
        products = []
        product_id = 1
        
        for category_name, category_data in CATEGORIES.items():
            for product in category_data["products"]:
                products.append({
                    "product_id": product_id,
                    "category": category_name,
                    "product_name": product["name"],
                    "mrp": product["price_range"][1],  # Maximum retail price
                    "selling_price": product["price_range"][0],  # Base selling price
                    "price_range_min": product["price_range"][0],
                    "price_range_max": product["price_range"][1],
                    "initial_stock": product["stock"],
                    "rating": round(np.random.uniform(3.5, 4.9), 1),
                    "reviews_count": np.random.randint(100, 10000),
                    "gst_rate": GST_RATES[category_name],
                    "category_weight": category_data["popularity_weight"],
                })
                product_id += 1
        
        self.products_df = pd.DataFrame(products)
        print(f"[OK] Generated {len(products)} products across {len(CATEGORIES)} categories")
        return self.products_df
    
    def generate_cities(self):
        """Generate Indian cities database"""
        cities = []
        city_id = 1
        
        for city_data in CITIES:
            cities.append({
                "city_id": city_id,
                "city_name": city_data["name"],
                "state": city_data["state"],
                "population_weight": city_data["population_weight"],
                "metro": "Yes" if city_data["population_weight"] >= 10 else "No",
            })
            city_id += 1
        
        self.cities_df = pd.DataFrame(cities)
        print(f"[OK] Generated {len(cities)} Indian cities")
        return self.cities_df
    
    def generate_customer_base(self, num_customers=10000):
        """Generate realistic Indian customer base"""
        customers = []
        customer_id = 10001  # Start from 10001 (Flipkart-style)
        
        # Choose customer segments based on distribution
        segments = list(CUSTOMER_SEGMENTS.keys())
        segment_weights = [0.25, 0.30, 0.20, 0.15, 0.10]  # Distribution
        
        for i in range(num_customers):
            segment = np.random.choice(segments, p=segment_weights)
            city = np.random.choice(self.cities_df['city_name'], 
                                   p=self.cities_df['population_weight']/self.cities_df['population_weight'].sum())
            
            registration_date = datetime(2008, 1, 1)  # Flipkart started 2007
            if i < num_customers * 0.1:  # 10% early adopters (2008-2010)
                registration_date = datetime(2008 + np.random.randint(0, 2), 
                                            np.random.randint(1, 13), 1)
            elif i < num_customers * 0.3:  # 20% joined 2011-2015
                registration_date = datetime(2011 + np.random.randint(0, 5), 
                                            np.random.randint(1, 13), 1)
            else:  # 70% joined 2016+
                registration_date = datetime(2016 + np.random.randint(0, 11), 
                                            np.random.randint(1, 13), 1)
            
            customers.append({
                "customer_id": customer_id,
                "customer_segment": segment,
                "city": city,
                "registration_date": registration_date,
                "lifetime_purchases": 0,  # Will update during simulation
                "is_repeat_customer": "No",
                "loyalty_tier": "Silver",  # Will update based on purchases
            })
            customer_id += 1
        
        self.customers_df = pd.DataFrame(customers)
        print(f"[OK] Generated {len(customers)} Indian customers")
        return self.customers_df
    
    def save_to_csv(self):
        """Save generated data to CSV"""
        self.products_df.to_csv("products_catalog.csv", index=False)
        self.cities_df.to_csv("cities.csv", index=False)
        self.customers_df.to_csv("customers_base.csv", index=False)
        
        print("\n[OK] Saved:")
        print("  - products_catalog.csv")
        print("  - cities.csv")
        print("  - customers_base.csv")
        return True

# MAIN EXECUTION
if __name__ == "__main__":
    print("=" * 60)
    print("GENERATING INDIAN RETAIL BASE DATA")
    print("=" * 60)
    
    generator = IndianRetailDataGenerator()
    
    # Generate data
    print("\n1. Generating product catalog...")
    generator.generate_products_catalog()
    
    print("\n2. Generating Indian cities...")
    generator.generate_cities()
    
    print("\n3. Generating customer base...")
    generator.generate_customer_base(num_customers=10000)
    
    print("\n4. Saving to CSV files...")
    generator.save_to_csv()
    
    # Show summaries
    print("\n" + "=" * 60)
    print("DATA SUMMARY")
    print("=" * 60)
    
    print("\nTOP 5 PRODUCTS BY CATEGORY:")
    for category in generator.products_df['category'].unique()[:3]:
        print(f"\n{category}:")
        cat_products = generator.products_df[generator.products_df['category'] == category].head(2)
        for _, prod in cat_products.iterrows():
            print(f"  - {prod['product_name']}: ₹{prod['selling_price']:.0f} - ₹{prod['mrp']:.0f}")
    
    print("\n\nCUSTOMER SEGMENTS DISTRIBUTION:")
    print(generator.customers_df['customer_segment'].value_counts())
    
    print("\n\nTOP CITIES BY WEIGHT:")
    print(generator.cities_df.nlargest(5, 'population_weight')[['city_name', 'state', 'population_weight']])
    
    print("\n" + "=" * 60)
