"""
Step 1: Generate a Realistic "Messy" Raw Dataset
=================================================
Creates a retail sales dataset with intentional data quality issues:
- Missing values
- Duplicates
- Outliers
- Inconsistent formatting
- Mixed data types
"""

import pandas as pd
import numpy as np
import random

np.random.seed(42)
random.seed(42)

N = 2000  # target rows before adding duplicates

# --- Product catalogue ---
categories = ['Electronics', 'Clothing', 'Groceries', 'Furniture', 'Sports', 'Books']
sub_categories = {
    'Electronics': ['Phones', 'Laptops', 'Tablets', 'Headphones', 'Cameras'],
    'Clothing':    ['Shirts', 'Pants', 'Dresses', 'Jackets', 'Shoes'],
    'Groceries':   ['Fruits', 'Vegetables', 'Dairy', 'Snacks', 'Beverages'],
    'Furniture':   ['Chairs', 'Tables', 'Sofas', 'Beds', 'Shelves'],
    'Sports':      ['Gym Equipment', 'Balls', 'Yoga Mats', 'Bikes', 'Swimwear'],
    'Books':       ['Fiction', 'Non-Fiction', 'Comics', 'Academic', 'Children'],
}

products = {}
for cat, subs in sub_categories.items():
    for sub in subs:
        pname = f"{sub[:-1] if sub.endswith('s') else sub} Pro" if cat == 'Electronics' else f"{sub} Item"
        products[(cat, sub)] = pname

cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata',
          'Pune', 'Jaipur', 'Lucknow', 'Ahmedabad']

payment_modes = ['Credit Card', 'Debit Card', 'UPI', 'Cash', 'Net Banking']

records = []
for i in range(N):
    cat = random.choice(categories)
    sub = random.choice(sub_categories[cat])
    product = products[(cat, sub)]

    # --- base realistic values ---
    price_map = {
        'Electronics': (200, 80000), 'Clothing': (300, 5000),
        'Groceries':   (20, 500),     'Furniture': (2000, 50000),
        'Sports':      (200, 15000),  'Books': (50, 1200),
    }
    low, high = price_map[cat]
    price = round(np.random.lognormal(np.log((low+high)/2), 0.5), 2)
    quantity = max(1, int(np.random.exponential(3)))

    date = pd.Timestamp('2023-01-01') + pd.Timedelta(days=random.randint(0, 729))
    city = random.choice(cities)
    payment = random.choice(payment_modes)
    rating = round(np.random.uniform(1, 5), 1)
    discount = round(random.choice([0, 0, 0, 5, 10, 15, 20, 25, 30]), 1)

    # --- inject messiness ---
    order_id = f"ORD-{10000+i}"

    # 8% chance: missing customer name
    cust_name = f"Customer_{i+1}"
    if random.random() < 0.08:
        cust_name = np.nan

    # 6% chance: missing city
    if random.random() < 0.06:
        city = np.nan

    # 5% chance: missing payment
    if random.random() < 0.05:
        payment = np.nan

    # 4% chance: missing rating
    if random.random() < 0.04:
        rating = np.nan

    # 3% chance: missing price
    if random.random() < 0.03:
        price = np.nan

    # Inconsistent city spelling
    if city == 'Bangalore' and random.random() < 0.3:
        city = 'Bengaluru'
    if city == 'Mumbai' and random.random() < 0.15:
        city = 'Bombay'

    # Inconsistent payment names
    if payment == 'Credit Card' and random.random() < 0.2:
        payment = 'CC'
    if payment == 'Debit Card' and random.random() < 0.2:
        payment = 'DC'
    if payment == 'UPI' and random.random() < 0.1:
        payment = 'upi'

    # Outliers in price (~2%)
    if random.random() < 0.02:
        price = round(random.uniform(100000, 500000), 2)

    # Outliers in quantity (~1%)
    if random.random() < 0.01:
        quantity = random.randint(500, 1000)

    # Negative price (data entry error) ~0.5%
    if random.random() < 0.005 and not pd.isna(price):
        price = -abs(price)

    # Zero quantity
    if random.random() < 0.01:
        quantity = 0

    # Discount as string sometimes
    if random.random() < 0.05:
        discount = f"{discount}%"

    records.append({
        'Order_ID':   order_id,
        'Date':       date.strftime('%d-%m-%Y') if random.random() > 0.1 else date.strftime('%Y/%m/%d'),
        'Customer':   cust_name,
        'City':       city,
        'Category':   cat,
        'Sub_Category': sub,
        'Product':    product,
        'Price':      price,
        'Quantity':   quantity,
        'Discount':   discount,
        'Payment':    payment,
        'Rating':     rating,
    })

# --- Add exact duplicates (30 rows) ---
dup_indices = random.sample(range(len(records)), 30)
for idx in dup_indices:
    records.append(records[idx].copy())

# --- Add near-duplicates (20 rows – same order ID, slight change) ---
near_dup_indices = random.sample(range(len(records) - 30), 20)
for idx in near_dup_indices:
    rec = records[idx].copy()
    rec['Quantity'] = rec.get('Quantity', 1) + random.randint(1, 3)
    records.append(rec)

df = pd.DataFrame(records)

# Shuffle
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
df.to_csv('/home/user/data-cleaning-viz/data/raw_sales_data.csv', index=False)
df.to_excel('/home/user/data-cleaning-viz/data/raw_sales_data.xlsx', index=False)

print(f"✅ Raw dataset generated: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"\n--- Sample ---")
print(df.head(10).to_string())
print(f"\n--- Missing Values ---")
print(df.isnull().sum())
print(f"\n--- Dtypes ---")
print(df.dtypes)
