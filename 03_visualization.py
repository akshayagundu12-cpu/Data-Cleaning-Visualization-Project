"""
Step 3: Data Visualization Dashboard
======================================
Creates a rich visual report with 15+ charts covering:
  - Sales trends & seasonality
  - Category & product analysis
  - Geographic distribution
  - Customer behavior insights
  - Correlation analysis
  - Payment & rating patterns
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# ── Global Style ──
plt.style.use('seaborn-v0_8-whitegrid')
PALETTE = ['#2196F3', '#4CAF50', '#FF9800', '#E91E63', '#9C27B0', '#00BCD4',
           '#FF5722', '#795548', '#607D8B', '#CDDC39']
CAT_COLORS = dict(zip(
    ['Electronics', 'Clothing', 'Groceries', 'Furniture', 'Sports', 'Books'],
    ['#2196F3', '#E91E63', '#4CAF50', '#FF9800', '#9C27B0', '#00BCD4']
))

OUTPUT_DIR = '/home/user/data-cleaning-viz/outputs'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Load Data ──
df = pd.read_csv('/home/user/data-cleaning-viz/data/cleaned_sales_data.csv', parse_dates=['Date'])

# ══════════════════════════════════════════════════════════════════════
# DASHBOARD 1: Executive Overview
# ══════════════════════════════════════════════════════════════════════
print("📊 Creating Dashboard 1: Executive Overview...")

fig = plt.figure(figsize=(22, 16))
fig.patch.set_facecolor('#f8f9fa')
gs = gridspec.GridSpec(3, 4, hspace=0.35, wspace=0.35)

# KPI Cards Row
kpis = {
    'Total Revenue': f"₹{df['Total_Sales'].sum()/1e6:.2f}M",
    'Total Orders': f"{len(df):,}",
    'Avg Order Value': f"₹{df['Total_Sales'].mean():,.0f}",
    'Avg Rating': f"{df['Rating'].mean():.2f} ⭐",
}

for i, (label, value) in enumerate(kpis.items()):
    ax = fig.add_subplot(gs[0, i])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis('off')
    bbox = FancyBboxPatch((0.05, 0.1), 0.9, 0.8, boxstyle="round,pad=0.05",
                           facecolor='white', edgecolor='#dee2e6', linewidth=2)
    ax.add_patch(bbox)
    ax.text(0.5, 0.62, value, ha='center', va='center', fontsize=22, fontweight='bold', color='#1a1a2e')
    ax.text(0.5, 0.32, label, ha='center', va='center', fontsize=12, color='#6c757d')

# Monthly Revenue Trend
ax1 = fig.add_subplot(gs[1, :2])
monthly = df.groupby('Month')['Total_Sales'].sum().reset_index()
monthly = monthly.sort_values('Month')
ax1.fill_between(range(len(monthly)), monthly['Total_Sales']/1e6, alpha=0.3, color='#2196F3')
ax1.plot(range(len(monthly)), monthly['Total_Sales']/1e6, 'o-', color='#2196F3', linewidth=2, markersize=5)
ax1.set_xticks(range(len(monthly)))
ax1.set_xticklabels([m[-5:] for m in monthly['Month']], rotation=45, ha='right', fontsize=8)
ax1.set_title('Monthly Revenue Trend (₹ Millions)', fontsize=13, fontweight='bold')
ax1.set_ylabel('Revenue (₹M)')
ax1.grid(axis='y', alpha=0.3)

# Category Revenue Pie
ax2 = fig.add_subplot(gs[1, 2:])
cat_sales = df.groupby('Category')['Total_Sales'].sum().sort_values(ascending=False)
wedges, texts, autotexts = ax2.pie(
    cat_sales, labels=cat_sales.index, autopct='%1.1f%%',
    colors=[CAT_COLORS.get(c, '#ccc') for c in cat_sales.index],
    startangle=140, pctdistance=0.8, textprops={'fontsize': 9}
)
for t in autotexts:
    t.set_fontsize(8)
    t.set_fontweight('bold')
ax2.set_title('Revenue Share by Category', fontsize=13, fontweight='bold')

# Top 10 Cities by Revenue
ax3 = fig.add_subplot(gs[2, :2])
city_rev = df.groupby('City')['Total_Sales'].sum().sort_values(ascending=True).tail(10)
bars = ax3.barh(city_rev.index, city_rev/1e6, color=PALETTE[:10], edgecolor='white')
ax3.set_xlabel('Revenue (₹M)')
ax3.set_title('Top 10 Cities by Revenue', fontsize=13, fontweight='bold')
for bar in bars:
    ax3.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
             f'₹{bar.get_width():.1f}M', va='center', fontsize=9)

# Payment Distribution
ax4 = fig.add_subplot(gs[2, 2:])
payment_counts = df['Payment'].value_counts()
ax4.bar(payment_counts.index, payment_counts, color=PALETTE[:5], edgecolor='white')
ax4.set_title('Payment Method Distribution', fontsize=13, fontweight='bold')
ax4.set_ylabel('Number of Orders')
ax4.tick_params(axis='x', rotation=20)

# Title
fig.suptitle('📊 Executive Sales Dashboard — Retail Analytics (2023–2024)',
             fontsize=20, fontweight='bold', y=0.98, color='#1a1a2e')

plt.savefig(f'{OUTPUT_DIR}/04_executive_dashboard.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✅ Saved: 04_executive_dashboard.png")

# ══════════════════════════════════════════════════════════════════════
# DASHBOARD 2: Category & Product Deep Dive
# ══════════════════════════════════════════════════════════════════════
print("📊 Creating Dashboard 2: Category Deep Dive...")

fig, axes = plt.subplots(2, 3, figsize=(22, 14))
fig.patch.set_facecolor('#f8f9fa')

# Category-wise metrics
for i, cat in enumerate(['Electronics', 'Clothing', 'Groceries', 'Furniture', 'Sports', 'Books']):
    row, col = divmod(i, 3)
    ax = axes[row][col]
    cat_df = df[df['Category'] == cat]
    
    monthly_cat = cat_df.groupby('Month')['Total_Sales'].sum().reset_index().sort_values('Month')
    ax.fill_between(range(len(monthly_cat)), monthly_cat['Total_Sales']/1e5, alpha=0.35,
                    color=CAT_COLORS[cat])
    ax.plot(range(len(monthly_cat)), monthly_cat['Total_Sales']/1e5, 'o-',
            color=CAT_COLORS[cat], linewidth=1.5, markersize=4)
    
    ax.set_title(f'{cat}\n(₹{cat_df["Total_Sales"].sum()/1e6:.2f}M | {len(cat_df)} orders | ⭐{cat_df["Rating"].mean():.1f})',
                 fontsize=11, fontweight='bold')
    ax.set_ylabel('Revenue (₹L)', fontsize=9)
    ax.tick_params(axis='x', labelsize=7, rotation=45)
    ax.set_xticks(range(0, len(monthly_cat), 3))
    ax.set_xticklabels([monthly_cat['Month'].iloc[j][-5:] for j in range(0, len(monthly_cat), 3)], fontsize=7)

fig.suptitle('📈 Category Performance — Monthly Revenue Trends',
             fontsize=18, fontweight='bold', y=1.01, color='#1a1a2e')
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/05_category_deep_dive.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✅ Saved: 05_category_deep_dive.png")

# ══════════════════════════════════════════════════════════════════════
# DASHBOARD 3: Statistical Insights
# ══════════════════════════════════════════════════════════════════════
print("📊 Creating Dashboard 3: Statistical Insights...")

fig = plt.figure(figsize=(22, 14))
fig.patch.set_facecolor('#f8f9fa')
gs = gridspec.GridSpec(2, 3, hspace=0.35, wspace=0.3)

# 1. Correlation Heatmap
ax1 = fig.add_subplot(gs[0, 0])
corr_cols = ['Price', 'Quantity', 'Discount', 'Rating', 'Total_Sales']
corr_matrix = df[corr_cols].corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='RdYlBu_r', center=0,
            ax=ax1, mask=mask, square=True, linewidths=1, vmin=-1, vmax=1)
ax1.set_title('Correlation Matrix', fontsize=13, fontweight='bold')

# 2. Price vs Rating scatter
ax2 = fig.add_subplot(gs[0, 1])
for cat in df['Category'].unique():
    subset = df[df['Category'] == cat]
    ax2.scatter(subset['Price'], subset['Rating'], alpha=0.4, s=20,
                color=CAT_COLORS.get(cat, '#ccc'), label=cat)
ax2.set_xlabel('Price (₹)')
ax2.set_ylabel('Rating')
ax2.set_title('Price vs Rating by Category', fontsize=13, fontweight='bold')
ax2.legend(fontsize=7, loc='lower right', ncol=2)

# 3. Rating Distribution by Category
ax3 = fig.add_subplot(gs[0, 2])
cat_order = df.groupby('Category')['Rating'].median().sort_values().index
sns.violinplot(data=df, x='Category', y='Rating', order=cat_order,
               palette=CAT_COLORS, ax=ax3, inner='quartile')
ax3.set_title('Rating Distribution by Category', fontsize=13, fontweight='bold')
ax3.tick_params(axis='x', rotation=30)

# 4. Discount Impact
ax4 = fig.add_subplot(gs[1, 0])
df['Discount_Bin'] = pd.cut(df['Discount'], bins=[-1, 0, 10, 20, 30],
                             labels=['0%', '1-10%', '11-20%', '21-30%'])
disc_impact = df.groupby('Discount_Bin', observed=True).agg(
    Avg_Sales=('Total_Sales', 'mean'), Avg_Rating=('Rating', 'mean'), Count=('Order_ID', 'count')
).reset_index()
x = range(len(disc_impact))
width = 0.35
bars1 = ax4.bar([i - width/2 for i in x], disc_impact['Avg_Sales']/1e3, width,
                label='Avg Sales (₹K)', color='#2196F3', alpha=0.8)
ax4_twin = ax4.twinx()
bars2 = ax4_twin.bar([i + width/2 for i in x], disc_impact['Avg_Rating'], width,
                      label='Avg Rating', color='#FF9800', alpha=0.8)
ax4.set_xticks(x)
ax4.set_xticklabels(disc_impact['Discount_Bin'])
ax4.set_ylabel('Avg Sales (₹K)')
ax4_twin.set_ylabel('Avg Rating')
ax4.set_title('Discount Impact on Sales & Rating', fontsize=13, fontweight='bold')
lines1, labels1 = ax4.get_legend_handles_labels()
lines2, labels2 = ax4_twin.get_legend_handles_labels()
ax4.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=8)

# 5. Day of Week pattern
ax5 = fig.add_subplot(gs[1, 1])
dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
dow_data = df.groupby('Day_of_Week')['Total_Sales'].sum().reindex(dow_order)
colors_dow = ['#607D8B']*5 + ['#E91E63', '#E91E63']
ax5.bar(dow_data.index, dow_data/1e6, color=colors_dow, edgecolor='white')
ax5.set_ylabel('Revenue (₹M)')
ax5.set_title('Revenue by Day of Week', fontsize=13, fontweight='bold')
ax5.tick_params(axis='x', rotation=30)
ax5.axhline(y=dow_data.mean()/1e6, color='red', linestyle='--', alpha=0.5, label='Average')
ax5.legend()

# 6. Quantity Distribution
ax6 = fig.add_subplot(gs[1, 2])
qty_dist = df['Quantity'].value_counts().sort_index()
ax6.bar(qty_dist.index, qty_dist.values, color='#4CAF50', edgecolor='white')
ax6.set_xlabel('Quantity per Order')
ax6.set_ylabel('Number of Orders')
ax6.set_title('Order Quantity Distribution', fontsize=13, fontweight='bold')
for idx, val in zip(qty_dist.index, qty_dist.values):
    ax6.text(idx, val + 5, str(val), ha='center', fontsize=8, fontweight='bold')

fig.suptitle('🔬 Statistical Insights Dashboard', fontsize=18, fontweight='bold', y=1.01, color='#1a1a2e')
plt.savefig(f'{OUTPUT_DIR}/06_statistical_insights.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✅ Saved: 06_statistical_insights.png")

# ══════════════════════════════════════════════════════════════════════
# DASHBOARD 4: Geographic & Payment Analysis
# ══════════════════════════════════════════════════════════════════════
print("📊 Creating Dashboard 4: Geographic & Payment Analysis...")

fig, axes = plt.subplots(2, 2, figsize=(20, 14))
fig.patch.set_facecolor('#f8f9fa')

# City × Category heatmap
ax1 = axes[0][0]
pivot = df.pivot_table(values='Total_Sales', index='City', columns='Category', aggfunc='sum', fill_value=0)
pivot = pivot.div(pivot.sum(axis=1), axis=0) * 100
sns.heatmap(pivot, annot=True, fmt='.1f', cmap='YlOrRd', ax=ax1, linewidths=0.5)
ax1.set_title('Category Revenue Mix by City (%)', fontsize=13, fontweight='bold')
ax1.tick_params(axis='y', rotation=0)

# City Avg Order Value
ax2 = axes[0][1]
city_aov = df.groupby('City')['Total_Sales'].mean().sort_values(ascending=True)
bar_colors = ['#E91E63' if v > city_aov.mean() else '#2196F3' for v in city_aov.values]
ax2.barh(city_aov.index, city_aov/1e3, color=bar_colors, edgecolor='white')
ax2.axvline(x=city_aov.mean()/1e3, color='red', linestyle='--', alpha=0.7, label=f'Avg: ₹{city_aov.mean()/1e3:.1f}K')
ax2.set_xlabel('Avg Order Value (₹K)')
ax2.set_title('Average Order Value by City', fontsize=13, fontweight='bold')
ax2.legend()

# Payment Method by Category
ax3 = axes[1][0]
pay_cat = df.groupby(['Category', 'Payment']).size().unstack(fill_value=0)
pay_cat_pct = pay_cat.div(pay_cat.sum(axis=1), axis=0) * 100
pay_cat_pct.plot(kind='bar', stacked=True, ax=ax3, color=PALETTE[:5], edgecolor='white')
ax3.set_ylabel('Percentage (%)')
ax3.set_title('Payment Method Mix by Category', fontsize=13, fontweight='bold')
ax3.legend(title='Payment', bbox_to_anchor=(1.02, 1), fontsize=8)
ax3.tick_params(axis='x', rotation=30)

# Payment × Revenue
ax4 = axes[1][1]
pay_rev = df.groupby('Payment').agg(
    Total=('Total_Sales', 'sum'), Avg=('Total_Sales', 'mean'), Count=('Order_ID', 'count')
).sort_values('Total', ascending=True)
ax4.barh(pay_rev.index, pay_rev['Total']/1e6, color=PALETTE[:5], edgecolor='white')
ax4.set_xlabel('Total Revenue (₹M)')
ax4.set_title('Total Revenue by Payment Method', fontsize=13, fontweight='bold')
for idx, (rev, cnt) in enumerate(zip(pay_rev['Total']/1e6, pay_rev['Count'])):
    ax4.text(rev + 0.05, idx, f'{cnt} orders', va='center', fontsize=9)

fig.suptitle('🗺️ Geographic & Payment Analytics Dashboard',
             fontsize=18, fontweight='bold', y=1.01, color='#1a1a2e')
plt.savefig(f'{OUTPUT_DIR}/07_geo_payment_dashboard.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✅ Saved: 07_geo_payment_dashboard.png")

# ══════════════════════════════════════════════════════════════════════
# DASHBOARD 5: Before vs After Cleaning Comparison
# ══════════════════════════════════════════════════════════════════════
print("📊 Creating Dashboard 5: Before vs After Cleaning...")

df_raw = pd.read_csv('/home/user/data-cleaning-viz/data/raw_sales_data.csv')

fig, axes = plt.subplots(2, 3, figsize=(22, 12))
fig.patch.set_facecolor('#f8f9fa')

# Missing values comparison
ax1 = axes[0][0]
miss_raw = df_raw.isnull().sum()
miss_clean = df.isnull().sum()
common_cols = [c for c in miss_raw.index if c in miss_clean.index]
x = range(len(common_cols))
width = 0.35
ax1.bar([i - width/2 for i in x], [miss_raw[c] for c in common_cols],
        width, label='Before', color='salmon', alpha=0.8)
ax1.bar([i + width/2 for i in x], [miss_clean.get(c, 0) for c in common_cols],
        width, label='After', color='#4CAF50', alpha=0.8)
ax1.set_xticks(x)
ax1.set_xticklabels(common_cols, rotation=45, ha='right', fontsize=7)
ax1.set_title('Missing Values: Before vs After', fontsize=12, fontweight='bold')
ax1.legend()

# Row count
ax2 = axes[0][1]
bars = ax2.bar(['Before', 'After'], [len(df_raw), len(df)], color=['salmon', '#4CAF50'],
               edgecolor='white', width=0.5)
ax2.set_title('Row Count: Before vs After', fontsize=12, fontweight='bold')
for bar in bars:
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10,
             f'{int(bar.get_height())}', ha='center', fontweight='bold')

# Price distribution
ax3 = axes[0][2]
ax3.hist(df_raw['Price'].dropna(), bins=50, alpha=0.5, color='salmon', label='Before', density=True)
ax3.hist(df['Price'], bins=50, alpha=0.5, color='#4CAF50', label='After', density=True)
ax3.set_title('Price Distribution: Before vs After', fontsize=12, fontweight='bold')
ax3.legend()

# Quantity distribution
ax4 = axes[1][0]
ax4.hist(df_raw['Quantity'], bins=30, alpha=0.5, color='salmon', label='Before', density=True)
ax4.hist(df['Quantity'], bins=30, alpha=0.5, color='#4CAF50', label='After', density=True)
ax4.set_title('Quantity Distribution: Before vs After', fontsize=12, fontweight='bold')
ax4.legend()

# Rating distribution
ax5 = axes[1][1]
ax5.hist(df_raw['Rating'].dropna(), bins=30, alpha=0.5, color='salmon', label='Before', density=True)
ax5.hist(df['Rating'], bins=30, alpha=0.5, color='#4CAF50', label='After', density=True)
ax5.set_title('Rating Distribution: Before vs After', fontsize=12, fontweight='bold')
ax5.legend()

# Summary text
ax6 = axes[1][2]
ax6.axis('off')
summary_text = """
    DATA CLEANING IMPACT
    ═══════════════════
    
    Duplicates Removed:  50
    Missing Values Fixed: 550+
    Outliers Treated:    235
    
    City Names Standardized
    Payment Labels Unified
    Date Formats Normalized
    Discount % Cleaned
    
    New Features Added: 6
    ─────────────────────
    Total_Sales
    Effective_Price
    Month, Quarter
    Day_of_Week
    Is_Weekend
    
    ✅ Zero missing values
    ✅ Consistent formatting
    ✅ Outlier-free data
"""
ax6.text(0.05, 0.95, summary_text, transform=ax6.transAxes, fontsize=10,
         verticalalignment='top', fontfamily='monospace',
         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

fig.suptitle('🔄 Before vs After Data Cleaning',
             fontsize=18, fontweight='bold', y=1.01, color='#1a1a2e')
plt.savefig(f'{OUTPUT_DIR}/08_before_vs_after.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✅ Saved: 08_before_vs_after.png")

# ══════════════════════════════════════════════════════════════════════
# DASHBOARD 6: Seasonal & Trend Analysis
# ══════════════════════════════════════════════════════════════════════
print("📊 Creating Dashboard 6: Seasonal & Trend Analysis...")

fig = plt.figure(figsize=(22, 10))
fig.patch.set_facecolor('#f8f9fa')
gs = gridspec.GridSpec(2, 4, hspace=0.4, wspace=0.35)

# Quarterly Revenue
ax1 = fig.add_subplot(gs[0, :2])
q_data = df.groupby('Quarter')['Total_Sales'].agg(['sum', 'mean', 'count'])
q_labels = ['Q1', 'Q2', 'Q3', 'Q4']
x = range(4)
bars = ax1.bar(x, q_data['sum']/1e6, color=[PALETTE[i] for i in range(4)], edgecolor='white')
ax1.set_xticks(x)
ax1.set_xticklabels(q_labels)
ax1.set_ylabel('Revenue (₹M)')
ax1.set_title('Quarterly Revenue', fontsize=13, fontweight='bold')
for bar, cnt in zip(bars, q_data['count']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
             f'{int(cnt)} orders', ha='center', fontsize=9)

# Category trends
ax2 = fig.add_subplot(gs[0, 2:])
for cat in df['Category'].unique():
    cat_monthly = df[df['Category'] == cat].groupby('Month')['Total_Sales'].sum().reset_index().sort_values('Month')
    ax2.plot(range(len(cat_monthly)), cat_monthly['Total_Sales']/1e5, '-o',
             color=CAT_COLORS[cat], label=cat, linewidth=1.5, markersize=3, alpha=0.8)
ax2.set_ylabel('Revenue (₹L)')
ax2.set_title('Category Revenue Trends', fontsize=13, fontweight='bold')
ax2.legend(fontsize=7, ncol=2, loc='upper right')
ax2.set_xticks(range(0, 24, 3))
ax2.set_xticklabels([f'M{m}' for m in range(1, 25, 3)], fontsize=8)

# Weekend vs Weekday
ax3 = fig.add_subplot(gs[1, 0])
weekend_data = df.groupby('Is_Weekend')['Total_Sales'].agg(['mean', 'count'])
ax3.bar(['Weekday', 'Weekend'], weekend_data['mean']/1e3, color=['#2196F3', '#E91E63'], edgecolor='white')
ax3.set_ylabel('Avg Order Value (₹K)')
ax3.set_title('Weekday vs Weekend AOV', fontsize=13, fontweight='bold')
for i, cnt in enumerate(weekend_data['count']):
    ax3.text(i, weekend_data['mean'].iloc[i]/1e3 + 0.2, f'{cnt} orders', ha='center', fontsize=9)

# Sub-category performance (Top 15)
ax4 = fig.add_subplot(gs[1, 1:3])
sub_rev = df.groupby('Sub_Category')['Total_Sales'].sum().sort_values(ascending=True).tail(15)
colors_sub = [CAT_COLORS.get(df[df['Sub_Category']==sc]['Category'].iloc[0], '#ccc') for sc in sub_rev.index]
ax4.barh(sub_rev.index, sub_rev/1e6, color=colors_sub, edgecolor='white')
ax4.set_xlabel('Revenue (₹M)')
ax4.set_title('Top 15 Sub-Categories by Revenue', fontsize=13, fontweight='bold')

# Year comparison
ax5 = fig.add_subplot(gs[1, 3])
df['Year'] = df['Date'].dt.year
year_data = df.groupby('Year')['Total_Sales'].agg(['sum', 'mean'])
bars = ax5.bar(year_data.index.astype(str), year_data['sum']/1e6, color=['#FF9800', '#4CAF50'], edgecolor='white')
ax5.set_ylabel('Revenue (₹M)')
ax5.set_title('Year-over-Year Revenue', fontsize=13, fontweight='bold')
for bar, avg in zip(bars, year_data['mean']):
    ax5.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
             f'AOV: ₹{avg/1e3:.0f}K', ha='center', fontsize=9)

fig.suptitle('📅 Seasonal & Trend Analysis Dashboard',
             fontsize=18, fontweight='bold', y=1.01, color='#1a1a2e')
plt.savefig(f'{OUTPUT_DIR}/09_seasonal_trends.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✅ Saved: 09_seasonal_trends.png")

print("\n" + "=" * 60)
print("🎉  ALL VISUALIZATIONS COMPLETE!")
print("=" * 60)
print(f"\nOutput files in: {OUTPUT_DIR}/")
for f in sorted(os.listdir(OUTPUT_DIR)):
    if f.endswith('.png'):
        print(f"  📊 {f}")
