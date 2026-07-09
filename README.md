# 📊 Data Cleaning & Visualization Project

A complete end-to-end data preprocessing, cleaning, and visual analytics project on a messy retail sales dataset.

---

## 🎯 Project Objective

Learn and demonstrate the full data pipeline: from **raw messy data** → **clean processed data** → **insightful visualizations** → **data-driven storytelling**.

---

## 📁 Project Structure

```
data-cleaning-viz/
├── data/
│   ├── raw_sales_data.csv        # Original messy dataset (2,050 rows)
│   ├── raw_sales_data.xlsx       # Same in Excel format
│   ├── cleaned_sales_data.csv    # Cleaned dataset (2,000 rows, 18 columns)
│   └── cleaned_sales_data.xlsx   # Same in Excel format
├── scripts/
│   ├── 01_generate_raw_data.py   # Generates the messy dataset
│   ├── 02_data_cleaning.py       # Full cleaning pipeline
│   └── 03_visualization.py       # Creates all dashboards
├── outputs/
│   ├── 01_initial_profile.png    # Missing values & duplicate profile
│   ├── 02_outliers_before.png    # Boxplots before outlier treatment
│   ├── 03_outliers_after.png     # Boxplots after outlier treatment
│   ├── 04_executive_dashboard.png
│   ├── 05_category_deep_dive.png
│   ├── 06_statistical_insights.png
│   ├── 07_geo_payment_dashboard.png
│   ├── 08_before_vs_after.png
│   ├── 09_seasonal_trends.png
│   ├── visual_report.html        # Interactive HTML report
│   └── cleaning_report.txt       # Text summary
└── README.md
```

---

## 🧹 Data Quality Issues Addressed

| Issue Type | Details | Resolution |
|---|---|---|
| **Duplicates** | 30 exact + 20 near-duplicates | `drop_duplicates()` with subset checks |
| **Missing Values** | 550+ across 5 columns | Mode/median imputation, grouped by Category |
| **Outliers** | 235 in Price & Quantity | IQR-based Winsorization |
| **Inconsistent Labels** | Bombay/Bengaluru, CC/DC/upi | Dictionary mapping |
| **Mixed Date Formats** | DD-MM-YYYY & YYYY/MM/DD | Custom parser with format fallback |
| **Discount as String** | "25%" instead of 25 | String replace + type conversion |
| **Negative Prices** | Data entry errors | Absolute value |
| **Zero Quantity** | Invalid orders | Set to 1 |

---

## 📈 Visualizations Created (9 Charts)

1. **Initial Profile** — Missing values & duplicate proportion
2. **Outliers Before** — Boxplots before treatment
3. **Outliers After** — Boxplots after treatment
4. **Executive Dashboard** — KPIs, monthly trends, category pie, top cities, payment dist
5. **Category Deep Dive** — 6-panel monthly trend per category
6. **Statistical Insights** — Correlation, scatter, violin, discount impact, day-of-week
7. **Geo & Payment Analytics** — City×Category heatmap, AOV by city, payment mixes
8. **Before vs After** — Side-by-side comparison of cleaning impact
9. **Seasonal Trends** — Quarterly, YoY, weekend analysis, sub-category rankings

---

## 🚀 How to Run

```bash
# Install dependencies
pip install pandas numpy matplotlib seaborn openpyxl

# Step 1: Generate raw data
python scripts/01_generate_raw_data.py

# Step 2: Clean the data
python scripts/02_data_cleaning.py

# Step 3: Create visualizations
python scripts/03_visualization.py

# Open the HTML report
open outputs/visual_report.html
```

---

## 🛠️ Tools & Libraries

- **Python 3** — Core language
- **Pandas** — Data manipulation & cleaning
- **NumPy** — Numerical operations
- **Matplotlib** — Plotting & dashboards
- **Seaborn** — Statistical visualizations
- **OpenPyXL** — Excel file export

---

## 💡 Key Insights

1. **Electronics dominates** revenue despite fewer orders (high avg price)
2. **Mumbai** is the top city by total sales
3. **Higher discounts** correlate with increased sales but slightly lower ratings
4. **UPI** is the most popular payment method
5. **Q4** shows peak revenue (festive season effect)
6. **Books & Groceries** receive the highest customer ratings
