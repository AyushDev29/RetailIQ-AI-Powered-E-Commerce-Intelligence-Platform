import pandas as pd
import numpy as np
from collections import Counter
import matplotlib.pyplot as plt

# Load the dataset
df = pd.read_excel('online_retail_II.xlsx')

print("=" * 60)
print("PATTERN ANALYSIS FROM UCI ONLINE RETAIL DATA")
print("=" * 60)

# 1. QUANTITY DISTRIBUTION
print("\n1. QUANTITY DISTRIBUTION:")
print(f"   Mean quantity: {df['Quantity'].mean():.2f}")
print(f"   Median quantity: {df['Quantity'].median():.2f}")
print(f"   Std Dev: {df['Quantity'].std():.2f}")
print(f"   Min: {df['Quantity'].min()}, Max: {df['Quantity'].max()}")

# Remove negative quantities (returns) for analysis
positive_qty = df[df['Quantity'] > 0]['Quantity']
print(f"\n   Positive quantities only:")
print(f"   Mean: {positive_qty.mean():.2f}")
print(f"   Median: {positive_qty.median():.2f}")

# Percentiles
print(f"   25th percentile: {positive_qty.quantile(0.25):.0f}")
print(f"   50th percentile: {positive_qty.quantile(0.50):.0f}")
print(f"   75th percentile: {positive_qty.quantile(0.75):.0f}")
print(f"   90th percentile: {positive_qty.quantile(0.90):.0f}")

# 2. PRICE DISTRIBUTION
print("\n2. PRICE DISTRIBUTION:")
positive_price = df[df['Price'] > 0]['Price']
print(f"   Mean price: £{positive_price.mean():.2f}")
print(f"   Median price: £{positive_price.median():.2f}")
print(f"   Std Dev: £{positive_price.std():.2f}")
print(f"   Min: £{positive_price.min():.2f}, Max: £{positive_price.max():.2f}")
print(f"   25th percentile: £{positive_price.quantile(0.25):.2f}")
print(f"   75th percentile: £{positive_price.quantile(0.75):.2f}")

# 3. ORDERS PER DAY
print("\n3. ORDERS PER DAY:")
df['Date'] = df['InvoiceDate'].dt.date
orders_per_day = df.groupby('Date').size()
print(f"   Average orders/day: {orders_per_day.mean():.0f}")
print(f"   Median orders/day: {orders_per_day.median():.0f}")
print(f"   Min orders/day: {orders_per_day.min()}")
print(f"   Max orders/day: {orders_per_day.max()}")
print(f"   Std Dev: {orders_per_day.std():.0f}")

# 4. ITEMS PER TRANSACTION (Invoice)
print("\n4. ITEMS PER TRANSACTION (Invoice):")
items_per_invoice = df.groupby('Invoice').size()
print(f"   Average items/invoice: {items_per_invoice.mean():.2f}")
print(f"   Median items/invoice: {items_per_invoice.median():.0f}")
print(f"   Min: {items_per_invoice.min()}, Max: {items_per_invoice.max()}")

# 5. TRANSACTION VALUE
print("\n5. TRANSACTION VALUE (Revenue per Invoice):")
df['LineTotal'] = df['Quantity'] * df['Price']
invoice_totals = df.groupby('Invoice')['LineTotal'].sum()
print(f"   Average transaction value: £{invoice_totals.mean():.2f}")
print(f"   Median transaction value: £{invoice_totals.median():.2f}")
print(f"   Min: £{invoice_totals.min():.2f}, Max: £{invoice_totals.max():.2f}")

# 6. RETURNS (NEGATIVE QUANTITIES)
print("\n6. RETURNS & CANCELLATIONS:")
returns = len(df[df['Quantity'] < 0])
total = len(df)
print(f"   Return lines: {returns} ({returns/total*100:.2f}% of all lines)")
print(f"   Return ratio: 1 return per {int(total/returns)} transactions")

# 7. TIME OF DAY PATTERN
print("\n7. ORDERS BY HOUR OF DAY:")
df['Hour'] = df['InvoiceDate'].dt.hour
hourly_distribution = df.groupby('Hour').size()
for hour in sorted(hourly_distribution.index):
    pct = hourly_distribution[hour] / len(df) * 100
    print(f"   Hour {hour:2d}:00 - {pct:5.2f}% ({hourly_distribution[hour]:5d} orders)")

# 8. DAY OF WEEK PATTERN
print("\n8. ORDERS BY DAY OF WEEK:")
df['DayOfWeek'] = df['InvoiceDate'].dt.day_name()
dow_distribution = df.groupby('DayOfWeek').size()
days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
for day in days_order:
    if day in dow_distribution.index:
        pct = dow_distribution[day] / len(df) * 100
        print(f"   {day:9s}: {pct:5.2f}% ({dow_distribution[day]:5d} orders)")

# 9. UNIQUE PRODUCTS BOUGHT TOGETHER
print("\n9. MULTI-ITEM ORDERS:")
single_item = len(items_per_invoice[items_per_invoice == 1])
multi_item = len(items_per_invoice[items_per_invoice > 1])
print(f"   Single-item orders: {single_item} ({single_item/len(items_per_invoice)*100:.1f}%)")
print(f"   Multi-item orders: {multi_item} ({multi_item/len(items_per_invoice)*100:.1f}%)")

# 10. REPEAT CUSTOMERS
print("\n10. CUSTOMER BEHAVIOR:")
customer_transactions = df.groupby('Customer ID').size()
print(f"   Total customers: {df['Customer ID'].nunique()}")
print(f"   Avg transactions per customer: {customer_transactions.mean():.2f}")
print(f"   Median transactions per customer: {customer_transactions.median():.0f}")
print(f"   Max transactions by one customer: {customer_transactions.max()}")

# 11. MONTHLY SEASONALITY
print("\n11. MONTHLY SEASONALITY:")
df['Month'] = df['InvoiceDate'].dt.to_period('M')
monthly_sales = df.groupby('Month')['LineTotal'].sum()
monthly_orders = df.groupby('Month').size()
monthly_avg = monthly_sales / monthly_orders
print(f"   Highest sales month: {monthly_sales.idxmax()} (£{monthly_sales.max():.0f})")
print(f"   Lowest sales month: {monthly_sales.idxmin()} (£{monthly_sales.min():.0f})")
print(f"   Average monthly revenue: £{monthly_sales.mean():.0f}")

print("\n" + "=" * 60)
