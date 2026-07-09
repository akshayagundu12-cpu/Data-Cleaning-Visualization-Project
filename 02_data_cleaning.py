"""
Step 2: Data Cleaning Pipeline
================================
Processes the raw dataset through:
  1. Initial profiling
  2. Duplicate removal
  3. Data type fixes
  4. Standardizing inconsistent values
  5. Handling missing values
  6. Outlier detection & treatment
  7. Feature engineering
  8. Final profiling & save
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os

OUTPUT_DIR = '/home/user/data-cleaning-viz/outputs'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ──────────────────────────────────────────────
# LOAD
# ──────────────────────────────────────────────
df = pd.read_csv('/home/user/data-cleaning-viz/data/raw_sales_data.csv')
print("=" * 70)
print("📊  INITIAL DATA PROFILING")
print("=" * 70)
print(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns\n")
print(df.info())
print("\n--- Missing Values ---")
print(df.isnull().sum())
print("\n--- Duplicate Rows ---")
print(f"Exact duplicates: {df.duplicated().sum()}")
print(f"Duplicate Order_IDs: {df.duplicated(subset='Order_ID', keep=False).sum()} rows")

# Save initial profile visual
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
miss = df.isnull().sum()
miss[miss > 0].sort_values().plot.barh(ax=axes[0], color='salmon', edgecolor='black')
axes[0].set_title('Missing Values by Column (Before Cleaning)')
axes[0].set_xlabel('Count')
df.duplicated().value_counts().plot.pie(ax=axes[1], labels=['Unique', 'Duplicate'],
                                        autopct='%1.1f%%', colors=['#66b3ff', '#ff6666'])
axes[1].set_title('Duplicate Row Proportion')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/01_initial_profile.png', dpi=150, bbox_inches='tight')
plt.close()
print("\n✅ Saved: 01_initial_profile.png")

# ──────────────────────────────────────────────
# 1. REMOVE DUPLICATES
# ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("🧹  STEP 1: Removing Duplicates")
print("=" * 70)
before = len(df)

# Exact duplicates first
exact_dups = df.duplicated().sum()
df = df.drop_duplicates()
print(f"  Removed {exact_dups} exact duplicates → {len(df)} rows")

# Near-duplicates: same Order_ID but different quantity → keep first
near_dups = df.duplicated(subset='Order_ID', keep='first').sum()
df = df.drop_duplicates(subset='Order_ID', keep='first').reset_index(drop=True)
print(f"  Removed {near_dups} near-duplicates → {len(df)} rows")
print(f"  Total rows removed: {before - len(df)}")

# ──────────────────────────────────────────────
# 2. FIX DATA TYPES
# ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("🔧  STEP 2: Fixing Data Types")
print("=" * 70)

# Date parsing (mixed formats)
def parse_date(d):
    for fmt in ('%d-%m-%Y', '%Y/%m/%d', '%Y-%m-%d'):
        try:
            return pd.to_datetime(d, format=fmt)
        except:
            continue
    return pd.NaT

df['Date'] = df['Date'].apply(parse_date)
print(f"  Date column parsed → dtype: {df['Date'].dtype}")
print(f"  Date range: {df['Date'].min()} to {df['Date'].max()}")

# Discount: strip '%' and convert to float
df['Discount'] = df['Discount'].astype(str).str.replace('%', '').astype(float)
print(f"  Discount cleaned (removed '%') → dtype: {df['Discount'].dtype}")

# Quantity to int
df['Quantity'] = df['Quantity'].astype(int)

# ──────────────────────────────────────────────
# 3. STANDARDIZE INCONSISTENT VALUES
# ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("📐  STEP 3: Standardizing Inconsistent Values")
print("=" * 70)

# City standardization
city_map = {'Bombay': 'Mumbai', 'Bengaluru': 'Bangalore'}
df['City'] = df['City'].replace(city_map)
print(f"  City mapping applied: {city_map}")
print(f"  Unique cities: {df['City'].dropna().unique()}")

# Payment standardization
payment_map = {'CC': 'Credit Card', 'DC': 'Debit Card', 'upi': 'UPI'}
df['Payment'] = df['Payment'].replace(payment_map)
print(f"  Payment mapping applied: {payment_map}")
print(f"  Unique payments: {df['Payment'].dropna().unique()}")

# Category title case
df['Category'] = df['Category'].str.title()
df['Sub_Category'] = df['Sub_Category'].str.title()

# ──────────────────────────────────────────────
# 4. HANDLE MISSING VALUES
# ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("🩹  STEP 4: Handling Missing Values")
print("=" * 70)
print("Before imputation:")
print(df.isnull().sum()[df.isnull().sum() > 0])

# Customer: fill with 'Unknown'
df['Customer'] = df['Customer'].fillna('Unknown')

# City: fill with mode per category
df['City'] = df.groupby('Category')['City'].transform(lambda x: x.fillna(x.mode().iloc[0] if not x.mode().empty else 'Unknown'))

# Price: fill with median per category
df['Price'] = df.groupby('Category')['Price'].transform(lambda x: x.fillna(x.median()))

# Payment: fill with mode
payment_mode = df['Payment'].mode().iloc[0]
df['Payment'] = df['Payment'].fillna(payment_mode)

# Rating: fill with median per category
df['Rating'] = df.groupby('Category')['Rating'].transform(lambda x: x.fillna(x.median()))

print("\nAfter imputation:")
print(df.isnull().sum())

# ──────────────────────────────────────────────
# 5. OUTLIER DETECTION & TREATMENT
# ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("🔍  STEP 5: Outlier Detection & Treatment")
print("=" * 70)

numeric_cols = ['Price', 'Quantity', 'Discount', 'Rating']

# Before treatment boxplot
fig, axes = plt.subplots(1, 4, figsize=(18, 5))
for i, col in enumerate(numeric_cols):
    bp = axes[i].boxplot(df[col].dropna(), patch_artist=True)
    bp['boxes'][0].set_facecolor('salmon')
    axes[i].set_title(f'{col} (Before)')
plt.suptitle('Outlier Detection – Before Treatment', fontsize=14, y=1.02)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/02_outliers_before.png', dpi=150, bbox_inches='tight')
plt.close()

def detect_outliers_iqr(series):
    Q1 = series.quantile(0.25)
    Q3 = series.quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    return lower, upper, ((series < lower) | (series > upper)).sum()

for col in ['Price', 'Quantity']:
    lower, upper, count = detect_outliers_iqr(df[col])
    print(f"  {col}: {count} outliers (bounds: [{lower:.2f}, {upper:.2f}])")
    # Cap outliers (Winsorization)
    df[col] = df[col].clip(lower=max(0, lower), upper=upper)

# Fix negative prices (data entry errors)
neg_price = (df['Price'] < 0).sum()
df.loc[df['Price'] < 0, 'Price'] = df['Price'].abs()
print(f"  Fixed {neg_price} negative prices → absolute value")

# Fix zero quantity
zero_qty = (df['Quantity'] == 0).sum()
df.loc[df['Quantity'] == 0, 'Quantity'] = 1
print(f"  Fixed {zero_qty} zero quantities → set to 1")

# After treatment boxplot
fig, axes = plt.subplots(1, 4, figsize=(18, 5))
for i, col in enumerate(numeric_cols):
    bp = axes[i].boxplot(df[col], patch_artist=True)
    bp['boxes'][0].set_facecolor('#66c2a5')
    axes[i].set_title(f'{col} (After)')
plt.suptitle('Outlier Detection – After Treatment', fontsize=14, y=1.02)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/03_outliers_after.png', dpi=150, bbox_inches='tight')
plt.close()
print("\n✅ Saved: 02_outliers_before.png & 03_outliers_after.png")

# ──────────────────────────────────────────────
# 6. FEATURE ENGINEERING
# ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("⚙️  STEP 6: Feature Engineering")
print("=" * 70)

df['Total_Sales'] = df['Price'] * df['Quantity']
df['Effective_Price'] = df['Price'] * (1 - df['Discount'] / 100)
df['Month'] = df['Date'].dt.to_period('M').astype(str)
df['Quarter'] = df['Date'].dt.quarter
df['Day_of_Week'] = df['Date'].dt.day_name()
df['Is_Weekend'] = df['Date'].dt.dayofweek >= 5

print("  New features: Total_Sales, Effective_Price, Month, Quarter, Day_of_Week, Is_Weekend")
print(f"\n  Total Sales range: ₹{df['Total_Sales'].min():,.2f} – ₹{df['Total_Sales'].max():,.2f}")

# ──────────────────────────────────────────────
# 7. FINAL PROFILE & SAVE
# ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("📋  FINAL DATA PROFILING")
print("=" * 70)
print(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"\nMissing values: {df.isnull().sum().sum()}")
print(f"\n--- Summary Statistics ---")
print(df.describe().to_string())

# Save cleaned data
df.to_csv('/home/user/data-cleaning-viz/data/cleaned_sales_data.csv', index=False)
df.to_excel('/home/user/data-cleaning-viz/data/cleaned_sales_data.xlsx', index=False)
print("\n✅ Cleaned data saved to data/cleaned_sales_data.csv & .xlsx")

# Cleaning summary report
summary = f"""
DATA CLEANING SUMMARY REPORT
{'='*50}

Original Dataset:  2050 rows × 12 columns
Cleaned Dataset:   {df.shape[0]} rows × {df.shape[1]} columns

Steps Performed:
  1. Removed {before - len(df)} duplicate rows (exact + near)
  2. Parsed mixed date formats → datetime
  3. Cleaned Discount column (% suffix removed)
  4. Standardized city names (Bombay→Mumbai, Bengaluru→Bangalore)
  5. Standardized payment modes (CC→Credit Card, DC→Debit Card, upi→UPI)
  6. Imputed missing values:
     - Customer → 'Unknown'
     - City → mode per Category
     - Price → median per Category
     - Payment → overall mode
     - Rating → median per Category
  7. Outlier treatment (IQR-based Winsorization for Price & Quantity)
  8. Fixed negative prices (→ absolute value)
  9. Fixed zero quantities (→ 1)
 10. Feature engineering: Total_Sales, Effective_Price, Month, Quarter, Day_of_Week, Is_Weekend

Final Missing Values: {df.isnull().sum().sum()}
"""

with open('/home/user/data-cleaning-viz/outputs/cleaning_report.txt', 'w') as f:
    f.write(summary)
print(summary)
