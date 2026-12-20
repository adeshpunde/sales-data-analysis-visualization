# Sales Data Analysis & Visualization

An end-to-end **Exploratory Data Analysis (EDA)** and data visualization project built with **Python, Pandas, Matplotlib, Seaborn, and Jupyter Notebook**. This project cleans a raw retail sales dataset of **10,565 transaction records** (Jan 2024 – Dec 2025) and transforms it into clear business insights covering revenue trends, product category performance, regional demand, seasonality, and discounting impact.

---

## Business Problem
Retail teams often struggle with raw transaction logs containing duplicate entries, missing attributes, and inconsistent formatting, making it difficult to answer core business questions:
- How is monthly revenue and profit trending year-over-year?
- Which product categories and sub-categories generate the highest revenue versus the strongest profit margins?
- Which regions and months drive peak demand?
- How aggressively do discounts erode overall profit margins?

---

## Tech Stack
- **Language:** Python 3.12
- **Data Manipulation:** Pandas, NumPy
- **Data Visualization:** Matplotlib, Seaborn
- **Environment:** Jupyter Notebook, VS Code

---

## Project Structure
```text
sales-data-analysis-visualization/
├── data/
│   ├── retail_sales_raw.csv           # Raw dataset (10,565 records with duplicates & missing values)
│   └── retail_sales_cleaned.csv       # Cleaned, analysis-ready dataset (10,302 records)
├── notebooks/
│   └── sales_data_analysis.ipynb      # Step-by-step EDA notebook with outputs & charts
├── src/
│   └── sales_analysis.py              # Standalone script to clean data & regenerate all charts
├── visualizations/
│   ├── 01_monthly_revenue_trend.png
│   ├── 02_category_revenue_profit.png
│   ├── 03_top_subcategories.png
│   ├── 04_region_category_heatmap.png
│   ├── 05_monthly_seasonality_heatmap.png
│   └── 06_discount_and_correlation_analysis.png
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Data Cleaning Summary
Starting from **10,565 raw records**, the cleaning pipeline resolves real-world data quality issues before analysis:
- **Removed Duplicates:** Dropped **245** exact duplicate order records.
- **Filtered Invalid Records:** Removed **18** rows containing zero/invalid order quantities.
- **Handled Missing Values:**
  - Imputed missing `Discount` values with `0.0`.
  - Recomputed missing `Sales` values directly from `Unit_Price * Quantity * (1 - Discount)`.
  - Mapped missing `Category` values from their corresponding `Sub_Category`.
  - Imputed missing `City` values using each region's mode and missing `Payment_Mode` using the overall mode.
- **Standardized Text:** Trimmed whitespace and normalized casing across `Region` and `Payment_Mode`.
- **Feature Engineering:** Created `Year`, `Month_Name`, `Year_Month`, `Quarter`, and `Profit_Margin_Pct`.
- **Final Clean Dataset:** **10,302 records**, **0 missing values**.

---

## Executive KPI Snapshot

| Metric | Value |
| :--- | :--- |
| **Total Revenue** | INR 132,052,336.03 |
| **Total Profit** | INR 19,948,390.84 |
| **Overall Profit Margin** | 15.11% |
| **Total Orders Analyzed** | 10,302 |
| **Unique Customers** | 3,059 |
| **Average Order Value (AOV)** | INR 12,818.13 |
| **YoY Revenue Growth (2024 → 2025)** | +8.76% |
| **Top Product Category** | Electronics (54.37% of revenue) |
| **Top Performing Region** | West (31.54% of revenue) |

---

## Visual Analysis & Key Findings

### 1. Monthly Revenue & Profit Trend
Revenue grew **+8.76% YoY**, with strong Q4 festive surges accounting for **34.12%** of total revenue and peaking in **December 2025 (INR 9.23M)**.

![Monthly Revenue & Profit Trend](visualizations/01_monthly_revenue_trend.png)

### 2. Category Revenue vs. Profit & Top Sub-Categories
**Electronics** generates the largest revenue share (**INR 71.79M / 54.37%**) at a **15.11%** average margin, while **Beauty & Personal Care (32.92%)** and **Apparel (28.34%)** deliver significantly higher margins per sale.

![Category Revenue vs Profit](visualizations/02_category_revenue_profit.png)

![Top 10 Sub-Categories](visualizations/03_top_subcategories.png)

### 3. Regional Demand & Monthly Seasonality Heatmaps
The **West (31.54%)** and **South (29.99%)** regions contribute over **61.5%** of total sales, while **East (15.86%)** represents an under-penetrated growth market.

![Region vs Category Heatmap](visualizations/04_region_category_heatmap.png)

![Monthly Seasonality Heatmap](visualizations/05_monthly_seasonality_heatmap.png)

### 4. Discount Impact & Metric Correlations
Offering steeper discounts sharply erodes profitability: average profit margin drops from **27.0% at 0% discount** to **7.6% at 30% discount**.

![Discount Impact and Correlation Matrix](visualizations/06_discount_and_correlation_analysis.png)

---

## Actionable Business Recommendations
1. **Prepare Ahead for Q4 Peaks:** Allocate higher stock levels and promotional budgets in Q3 to capture October–December festive demand without stockouts.
2. **Bundle High-Margin Categories:** Pair high-volume Electronics purchases with high-margin Accessories, Apparel, or Personal Care bundles to lift net margin.
3. **Expand in Under-Indexed Regions:** Launch localized campaigns and faster fulfillment options in the East and North regions to balance regional reliance.
4. **Enforce Discount Guardrails:** Keep standard promotional discounts at or below 15%, reserving 20–30% discounts strictly for clearance stock.

---

## How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/sales-data-analysis-visualization.git
   cd sales-data-analysis-visualization
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the automated analysis pipeline:**
   ```bash
   python src/sales_analysis.py
   ```

4. **Explore the Jupyter Notebook interactively:**
   ```bash
   jupyter notebook notebooks/sales_data_analysis.ipynb
   ```

---

## Author
**Adesh Punde**  
Aspiring Data Analyst | Python | SQL | Power BI | Excel  
- LinkedIn: [linkedin.com/in/adesh-punde](https://www.linkedin.com/in/adesh-punde/)
- Email: adeshpunde1234@gmail.com
