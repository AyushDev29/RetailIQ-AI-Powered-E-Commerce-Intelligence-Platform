import pandas as pd

# Load the generated data
orders = pd.read_csv("output/daily_sales/2026-12-09_orders.csv")
items = pd.read_csv("output/daily_sales/2026-12-09_items.csv")

print("=" * 80)
print("SAMPLE GENERATED DATA - December 9, 2026")
print("=" * 80)

print("\nFIRST 5 ORDERS:")
print(orders[['order_id', 'customer_id', 'order_datetime', 'total_amount', 'payment_method', 'order_status']].head())

print("\n\nFIRST 5 ORDER ITEMS:")
print(items[['item_id', 'order_id', 'product_name', 'category', 'quantity', 'unit_price', 'discount_percent', 'item_total']].head())

print("\n\nDATA STATISTICS:")
print(f"Total Orders: {len(orders):,}")
print(f"Total Items: {len(items):,}")
print(f"Total Revenue: INR {orders['total_amount'].sum():,.0f}")
print(f"Average Order: INR {orders['total_amount'].mean():,.0f}")
print(f"Min Order: INR {orders['total_amount'].min():,.0f}")
print(f"Max Order: INR {orders['total_amount'].max():,.0f}")

print("\n\nCATEGORY DISTRIBUTION:")
print(items['category'].value_counts())

print("\n\nCITY DISTRIBUTION (Top 10):")
print(orders['delivery_city'].value_counts().head(10))

print("\n\nCUSTOMER SEGMENT DISTRIBUTION:")
print(orders['customer_segment'].value_counts())

print("=" * 80)
