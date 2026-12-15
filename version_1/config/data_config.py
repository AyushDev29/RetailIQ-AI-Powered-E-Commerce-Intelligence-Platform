"""
Indian E-Commerce Product Catalog
Flipkart-style categories with realistic Indian product names and pricing
"""

# PRODUCT CATEGORIES AND SUBCATEGORIES
CATEGORIES = {
    "Electronics": {
        "products": [
            {"name": "iPhone 15 Pro", "price_range": (99999, 129999), "stock": 500},
            {"name": "Samsung Galaxy S24", "price_range": (79999, 99999), "stock": 600},
            {"name": "OnePlus 12", "price_range": (59999, 69999), "stock": 800},
            {"name": "Xiaomi 14", "price_range": (49999, 59999), "stock": 1000},
            {"name": "Realme 12 Pro", "price_range": (29999, 39999), "stock": 1200},
            {"name": "POCO X6 Pro", "price_range": (24999, 34999), "stock": 1500},
        ],
        "avg_price": 55000,
        "popularity_weight": 35,  # % of sales value
    },
    
    "Mobiles & Accessories": {
        "products": [
            {"name": "USB-C Fast Charger", "price_range": (299, 599), "stock": 5000},
            {"name": "Phone Case - Leather", "price_range": (199, 499), "stock": 10000},
            {"name": "Tempered Glass Screen Protector", "price_range": (99, 299), "stock": 8000},
            {"name": "Mobile Power Bank 20000mAh", "price_range": (699, 1499), "stock": 3000},
            {"name": "Wireless Charger Pad", "price_range": (499, 999), "stock": 2000},
            {"name": "Phone Stand - Adjustable", "price_range": (199, 399), "stock": 4000},
            {"name": "Bluetooth Headphones", "price_range": (1499, 4999), "stock": 2000},
            {"name": "Mobile Screen Protector - Glass", "price_range": (149, 399), "stock": 6000},
        ],
        "avg_price": 1200,
        "popularity_weight": 20,
    },
    
    "Fashion - Men": {
        "products": [
            {"name": "Cotton T-Shirt", "price_range": (299, 699), "stock": 10000},
            {"name": "Formal Shirt - Cotton", "price_range": (699, 1499), "stock": 5000},
            {"name": "Jeans - Slim Fit", "price_range": (1199, 2999), "stock": 8000},
            {"name": "Casual Shorts", "price_range": (499, 1299), "stock": 6000},
            {"name": "Sports Shoes - Running", "price_range": (1999, 4999), "stock": 4000},
            {"name": "Casual Shoes - Sneakers", "price_range": (1499, 3999), "stock": 5000},
            {"name": "Winter Jacket", "price_range": (1999, 5999), "stock": 2000},
            {"name": "Leather Wallet", "price_range": (299, 1499), "stock": 3000},
        ],
        "avg_price": 1800,
        "popularity_weight": 15,
    },
    
    "Fashion - Women": {
        "products": [
            {"name": "Cotton Kurti", "price_range": (399, 999), "stock": 8000},
            {"name": "Saree - Cotton", "price_range": (699, 2499), "stock": 4000},
            {"name": "Women's Jeans", "price_range": (799, 2499), "stock": 7000},
            {"name": "Women's Top - Cotton", "price_range": (299, 799), "stock": 10000},
            {"name": "Women's Sports Shoes", "price_range": (1499, 4999), "stock": 3000},
            {"name": "Casual Dress", "price_range": (699, 1999), "stock": 5000},
            {"name": "Dupatta - Traditional", "price_range": (299, 1299), "stock": 4000},
            {"name": "Women's Handbag", "price_range": (499, 2999), "stock": 3000},
        ],
        "avg_price": 1500,
        "popularity_weight": 12,
    },
    
    "Home & Furniture": {
        "products": [
            {"name": "Double Bed - Wood", "price_range": (12999, 34999), "stock": 100},
            {"name": "Dining Table - 4 Seater", "price_range": (8999, 24999), "stock": 150},
            {"name": "Sofa Set - 3 Seater", "price_range": (19999, 59999), "stock": 80},
            {"name": "Wardrobe - 2 Door", "price_range": (8999, 19999), "stock": 120},
            {"name": "Coffee Table", "price_range": (2999, 8999), "stock": 300},
            {"name": "Bookshelf - 5 Shelf", "price_range": (3999, 9999), "stock": 250},
            {"name": "Kitchen Trolley", "price_range": (2999, 7999), "stock": 400},
            {"name": "Bedsheet Set - Cotton", "price_range": (699, 2499), "stock": 5000},
        ],
        "avg_price": 12000,
        "popularity_weight": 10,
    },
    
    "Beauty & Personal Care": {
        "products": [
            {"name": "Fairness Cream - 50ml", "price_range": (149, 599), "stock": 5000},
            {"name": "Lipstick - Red", "price_range": (199, 699), "stock": 3000},
            {"name": "Hair Shampoo - 200ml", "price_range": (99, 399), "stock": 8000},
            {"name": "Hair Conditioner - 200ml", "price_range": (99, 399), "stock": 7000},
            {"name": "Face Wash - Ayurvedic", "price_range": (99, 299), "stock": 10000},
            {"name": "Moisturizing Lotion", "price_range": (149, 499), "stock": 6000},
            {"name": "Perfume - 100ml", "price_range": (299, 1499), "stock": 2000},
            {"name": "Deodorant Spray", "price_range": (99, 299), "stock": 4000},
        ],
        "avg_price": 400,
        "popularity_weight": 8,
    },
    
    "Books & Media": {
        "products": [
            {"name": "Novel - Hindi Fiction", "price_range": (99, 299), "stock": 2000},
            {"name": "English Novel - Mystery", "price_range": (199, 599), "stock": 1500},
            {"name": "Self-Help Book", "price_range": (149, 499), "stock": 1200},
            {"name": "Children's Book", "price_range": (99, 299), "stock": 2000},
            {"name": "Cookbook - Indian Recipes", "price_range": (199, 699), "stock": 800},
            {"name": "Magazine - Monthly", "price_range": (49, 199), "stock": 3000},
        ],
        "avg_price": 300,
        "popularity_weight": 5,
    },
    
    "Groceries & Daily Essentials": {
        "products": [
            {"name": "Rice - 5kg", "price_range": (299, 599), "stock": 10000},
            {"name": "Dal - Masoor 1kg", "price_range": (99, 199), "stock": 8000},
            {"name": "Oil - Sunflower 1L", "price_range": (149, 299), "stock": 6000},
            {"name": "Salt - Iodized 1kg", "price_range": (19, 49), "stock": 15000},
            {"name": "Sugar - 1kg", "price_range": (39, 99), "stock": 12000},
            {"name": "Tea - Assam Black", "price_range": (99, 299), "stock": 5000},
            {"name": "Coffee - Instant", "price_range": (149, 399), "stock": 3000},
            {"name": "Spices - Turmeric 100g", "price_range": (49, 149), "stock": 7000},
        ],
        "avg_price": 250,
        "popularity_weight": 10,
    },
    
    "Sports & Outdoors": {
        "products": [
            {"name": "Yoga Mat - Non-Slip", "price_range": (299, 899), "stock": 2000},
            {"name": "Dumbbells Set - 10kg", "price_range": (1499, 3999), "stock": 1000},
            {"name": "Cricket Bat - Leather Ball", "price_range": (699, 2999), "stock": 1200},
            {"name": "Badminton Racket Set", "price_range": (699, 1999), "stock": 1500},
            {"name": "Football - Official Size", "price_range": (299, 999), "stock": 1000},
            {"name": "Water Bottle - 1L", "price_range": (199, 699), "stock": 5000},
            {"name": "Sports Cap - Cotton", "price_range": (199, 499), "stock": 3000},
        ],
        "avg_price": 1200,
        "popularity_weight": 3,
    },
    
    "Toys & Games": {
        "products": [
            {"name": "LEGO Building Set", "price_range": (699, 2999), "stock": 1000},
            {"name": "Action Figure - Superhero", "price_range": (199, 699), "stock": 2000},
            {"name": "Puzzle Game - 500 pieces", "price_range": (199, 599), "stock": 1500},
            {"name": "Board Game - Ludo", "price_range": (299, 699), "stock": 2000},
            {"name": "Toy Car - RC", "price_range": (699, 1999), "stock": 1200},
            {"name": "Doll with Accessories", "price_range": (299, 999), "stock": 1500},
        ],
        "avg_price": 900,
        "popularity_weight": 2,
    },
}

# INDIAN CITIES (Metros and Tier-2 cities)
CITIES = [
    {"name": "Bangalore", "state": "Karnataka", "population_weight": 15},
    {"name": "Mumbai", "state": "Maharashtra", "population_weight": 14},
    {"name": "Delhi", "state": "Delhi", "population_weight": 13},
    {"name": "Hyderabad", "state": "Telangana", "population_weight": 10},
    {"name": "Chennai", "state": "Tamil Nadu", "population_weight": 8},
    {"name": "Pune", "state": "Maharashtra", "population_weight": 7},
    {"name": "Kolkata", "state": "West Bengal", "population_weight": 6},
    {"name": "Ahmedabad", "state": "Gujarat", "population_weight": 6},
    {"name": "Jaipur", "state": "Rajasthan", "population_weight": 5},
    {"name": "Lucknow", "state": "Uttar Pradesh", "population_weight": 4},
    {"name": "Chandigarh", "state": "Chandigarh", "population_weight": 3},
    {"name": "Indore", "state": "Madhya Pradesh", "population_weight": 3},
    {"name": "Bhopal", "state": "Madhya Pradesh", "population_weight": 2},
    {"name": "Coimbatore", "state": "Tamil Nadu", "population_weight": 2},
    {"name": "Visakhapatnam", "state": "Andhra Pradesh", "population_weight": 2},
]

# PAYMENT METHODS (India-specific)
PAYMENT_METHODS = {
    "UPI": 35,              # 35% - Most popular in India
    "Credit Card": 15,      # 15%
    "Debit Card": 20,       # 20%
    "Wallet": 15,           # 15% (Paytm, Google Pay, Amazon Pay)
    "Net Banking": 10,      # 10%
    "COD": 5,               # 5% - Cash on Delivery
}

# CUSTOMER SEGMENTS
CUSTOMER_SEGMENTS = {
    "Student": {
        "avg_budget": 2000,
        "category_preferences": {
            "Electronics": 0.1,
            "Mobiles & Accessories": 0.25,
            "Fashion - Men": 0.15,
            "Fashion - Women": 0.15,
            "Books & Media": 0.15,
            "Sports & Outdoors": 0.1,
            "Toys & Games": 0.1,
        },
        "peak_hours": [20, 21, 22, 23],  # 8 PM - 11 PM
        "frequency": 0.3,  # Orders per week
    },
    
    "Office Worker": {
        "avg_budget": 5000,
        "category_preferences": {
            "Electronics": 0.2,
            "Mobiles & Accessories": 0.2,
            "Fashion - Men": 0.15,
            "Fashion - Women": 0.15,
            "Home & Furniture": 0.1,
            "Beauty & Personal Care": 0.1,
            "Sports & Outdoors": 0.1,
        },
        "peak_hours": [10, 11, 12, 18, 19, 20],  # Office hours + evening
        "frequency": 0.5,
    },
    
    "Housewife": {
        "avg_budget": 3000,
        "category_preferences": {
            "Groceries & Daily Essentials": 0.3,
            "Home & Furniture": 0.15,
            "Beauty & Personal Care": 0.15,
            "Fashion - Women": 0.15,
            "Mobiles & Accessories": 0.1,
            "Books & Media": 0.1,
            "Sports & Outdoors": 0.05,
        },
        "peak_hours": [14, 15, 16, 20, 21, 22],  # Afternoon + evening
        "frequency": 0.6,
    },
    
    "Business Owner": {
        "avg_budget": 15000,
        "category_preferences": {
            "Electronics": 0.25,
            "Home & Furniture": 0.2,
            "Mobiles & Accessories": 0.15,
            "Fashion - Men": 0.15,
            "Fashion - Women": 0.1,
            "Sports & Outdoors": 0.15,
        },
        "peak_hours": [9, 10, 11, 18, 19],  # Business hours
        "frequency": 1.0,
    },
    
    "Retired Person": {
        "avg_budget": 2500,
        "category_preferences": {
            "Books & Media": 0.2,
            "Groceries & Daily Essentials": 0.25,
            "Home & Furniture": 0.15,
            "Beauty & Personal Care": 0.15,
            "Sports & Outdoors": 0.1,
            "Fashion - Men": 0.15,
        },
        "peak_hours": [10, 11, 15, 16],  # Morning + afternoon
        "frequency": 0.3,
    },
}

# ORDER STATUS OPTIONS
ORDER_STATUSES = {
    "Delivered": 90,        # 90% successful deliveries
    "Returned": 5,          # 5% returned
    "Cancelled": 3,         # 3% cancelled
    "In Transit": 2,        # 2% still in transit
}

# GST RATES BY CATEGORY (India GST rules)
GST_RATES = {
    "Electronics": 0.18,
    "Mobiles & Accessories": 0.12,
    "Fashion - Men": 0.05,
    "Fashion - Women": 0.05,
    "Home & Furniture": 0.18,
    "Beauty & Personal Care": 0.18,
    "Books & Media": 0.00,  # Books are exempt
    "Groceries & Daily Essentials": 0.05,
    "Sports & Outdoors": 0.12,
    "Toys & Games": 0.12,
}

# REAL-WORLD EVENTS (Affect demand multiplier)
REAL_WORLD_EVENTS = {
    # (month, day): event_name, demand_multiplier
    (10, 1): ("Diwali Shopping Season Starts", 1.5),
    (10, 15): ("Diwali Festival", 1.8),
    (11, 1): ("Post-Diwali Sales", 1.4),
    (12, 15): ("Christmas & New Year Sales", 1.6),
    (1, 1): ("New Year - Gym/Fitness Products", 1.3),
    (5, 1): ("Summer Sale", 1.2),
    (8, 15): ("Independence Day", 1.1),
    (3, 8): ("International Women's Day Sale", 1.25),
}

# INFLATION RATES (Year-over-year %)
INFLATION_RATES = {
    2000: 0.03,
    2001: 0.035,
    2002: 0.025,
    2003: 0.035,
    2004: 0.045,
    2005: 0.038,
    2006: 0.055,
    2007: 0.065,
    2008: 0.08,   # Global financial crisis impact
    2009: 0.045,
    2010: 0.055,
    2011: 0.065,
    2012: 0.075,
    2013: 0.08,
    2014: 0.055,
    2015: 0.045,
    2016: 0.054,
    2017: 0.063,
    2018: 0.054,
    2019: 0.082,
    2020: 0.07,   # COVID impact
    2021: 0.065,
    2022: 0.082,  # Post-COVID inflation
    2023: 0.075,
    2024: 0.055,
    2025: 0.052,
    2026: 0.048,
}

# E-COMMERCE MARKET GROWTH (Annual growth rate %)
# How the market grew each year
MARKET_GROWTH_RATE = {
    2000: 0.0,      # E-commerce didn't exist in India
    2001: 0.0,
    2002: 0.1,      # 10% growth (very small base)
    2003: 0.2,
    2004: 0.3,
    2005: 0.4,
    2006: 0.5,
    2007: 0.6,
    2008: 0.7,      # Flipkart founded 2007, rapid growth
    2009: 0.8,
    2010: 1.0,      # 100% growth
    2011: 0.9,
    2012: 1.1,
    2013: 1.3,
    2014: 1.5,
    2015: 1.4,
    2016: 1.3,
    2017: 1.2,
    2018: 1.1,
    2019: 1.0,
    2020: 0.8,      # Mature market growth slowing
    2021: 0.6,
    2022: 0.5,
    2023: 0.45,
    2024: 0.4,
    2025: 0.38,
    2026: 0.35,
}

print("[OK] Product catalog configuration loaded")
print(f"[OK] Categories: {len(CATEGORIES)}")
print(f"[OK] Cities: {len(CITIES)}")
print(f"[OK] Customer segments: {len(CUSTOMER_SEGMENTS)}")
