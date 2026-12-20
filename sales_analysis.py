"""
Sales Data Analysis & Visualization Pipeline
============================================
Author: Adesh Punde
Description:
    End-to-end retail sales data cleaning, exploratory data analysis (EDA),
    and visualization pipeline using Python, Pandas, Matplotlib, and Seaborn.
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

warnings.filterwarnings("ignore")

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "retail_sales_raw.csv")
CLEAN_DATA_PATH = os.path.join(BASE_DIR, "data", "retail_sales_cleaned.csv")
VIZ_DIR = os.path.join(BASE_DIR, "visualizations")

os.makedirs(VIZ_DIR, exist_ok=True)

# Global chart styling
sns.set_theme(style="whitegrid", font_scale=1.05)
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#CCCCCC",
    "axes.titleweight": "bold",
    "axes.labelweight": "bold",
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "font.family": "sans-serif"
})

NAVY = "#1B365D"
TEAL = "#008080"
CORAL = "#E07A5F"
SLATE = "#4A5568"
GOLD = "#D97706"


def load_data(path: str) -> pd.DataFrame:
    """Load raw retail sales CSV dataset."""
    df = pd.read_csv(path)
    print(f"[1/4] Loaded raw dataset: {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean missing values, duplicates, invalid quantities, and formatting issues."""
    df = df.copy()
    initial_rows = len(df)

    # 1. Remove exact duplicate records
    dup_count = df.duplicated().sum()
    df = df.drop_duplicates().reset_index(drop=True)

    # 2. Standardize text fields (trim whitespace & fix casing)
    df["Region"] = df["Region"].astype(str).str.strip().str.title()
    payment_map = {
        "upi": "UPI",
        "credit card": "Credit Card",
        "debit card": "Debit Card",
        "net banking": "Net Banking",
        "cash on delivery": "Cash on Delivery",
    }
    df["Payment_Mode"] = (
        df["Payment_Mode"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(payment_map)
    )

    # 3. Parse Order_Date and drop invalid dates if any
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    df = df.dropna(subset=["Order_Date"])

    # 4. Remove rows with invalid Quantity (<= 0)
    invalid_qty = (df["Quantity"] <= 0).sum()
    df = df[df["Quantity"] > 0].copy()

    # 5. Handle missing values systematically
    # - Impute Discount with 0.0 (no discount applied)
    df["Discount"] = df["Discount"].fillna(0.0)

    # - Recompute missing Sales from Unit_Price * Quantity * (1 - Discount)
    missing_sales_mask = df["Sales"].isna()
    df.loc[missing_sales_mask, "Sales"] = (
        df.loc[missing_sales_mask, "Unit_Price"]
        * df.loc[missing_sales_mask, "Quantity"]
        * (1 - df.loc[missing_sales_mask, "Discount"])
    ).round(2)

    # - Fill missing Category by mapping from Sub_Category mode
    subcat_to_cat = (
        df.dropna(subset=["Category"])
        .groupby("Sub_Category")["Category"]
        .agg(lambda s: s.mode().iloc[0])
        .to_dict()
    )
    df["Category"] = df["Category"].fillna(df["Sub_Category"].map(subcat_to_cat))

    # - Fill missing City with most frequent city in that Region
    region_to_city = (
        df.dropna(subset=["City"])
        .groupby("Region")["City"]
        .agg(lambda s: s.mode().iloc[0])
        .to_dict()
    )
    df["City"] = df["City"].fillna(df["Region"].map(region_to_city))

    # - Fill missing Payment_Mode with overall mode
    df["Payment_Mode"] = df["Payment_Mode"].fillna(df["Payment_Mode"].mode().iloc[0])

    # 6. Feature engineering for time-series and profitability analysis
    df["Year"] = df["Order_Date"].dt.year
    df["Month_Num"] = df["Order_Date"].dt.month
    df["Month_Name"] = df["Order_Date"].dt.strftime("%b")
    df["Year_Month"] = df["Order_Date"].dt.to_period("M").astype(str)
    df["Quarter"] = "Q" + df["Order_Date"].dt.quarter.astype(str)
    df["Profit_Margin_Pct"] = np.where(
        df["Sales"] > 0, (df["Profit"] / df["Sales"]) * 100, 0.0
    ).round(2)

    df = df.sort_values("Order_Date").reset_index(drop=True)

    print("[2/4] Cleaning complete:")
    print(f"      - Exact duplicates removed : {dup_count:,}")
    print(f"      - Invalid quantities fixed : {invalid_qty:,} rows removed")
    print(f"      - Remaining missing values : {df.isnull().sum().sum()}")
    print(f"      - Final clean dataset      : {len(df):,} rows (from {initial_rows:,} raw)")

    df.to_csv(CLEAN_DATA_PATH, index=False)
    return df


def print_kpi_summary(df: pd.DataFrame) -> dict:
    """Compute and display executive KPI summary."""
    total_revenue = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    total_orders = df["Order_ID"].nunique()
    unique_customers = df["Customer_ID"].nunique()
    avg_order_value = total_revenue / total_orders
    overall_margin = (total_profit / total_revenue) * 100

    rev_2024 = df.loc[df["Year"] == 2024, "Sales"].sum()
    rev_2025 = df.loc[df["Year"] == 2025, "Sales"].sum()
    yoy_growth = ((rev_2025 - rev_2024) / rev_2024) * 100

    top_cat = df.groupby("Category")["Sales"].sum().idxmax()
    top_cat_rev = df.groupby("Category")["Sales"].sum().max()
    top_region = df.groupby("Region")["Sales"].sum().idxmax()
    top_region_rev = df.groupby("Region")["Sales"].sum().max()

    print("\n[3/4] Executive KPI Summary")
    print("-" * 52)
    print(f"Total Revenue        : INR {total_revenue:,.2f}")
    print(f"Total Profit         : INR {total_profit:,.2f}")
    print(f"Overall Profit Margin: {overall_margin:.2f}%")
    print(f"Total Orders         : {total_orders:,}")
    print(f"Unique Customers     : {unique_customers:,}")
    print(f"Average Order Value  : INR {avg_order_value:,.2f}")
    print(f"YoY Revenue Growth   : {yoy_growth:+.2f}% (2024 -> 2025)")
    print(f"Top Category         : {top_cat} (INR {top_cat_rev:,.2f})")
    print(f"Top Region           : {top_region} (INR {top_region_rev:,.2f})")
    print("-" * 52)

    return {
        "total_revenue": total_revenue,
        "total_profit": total_profit,
        "overall_margin": overall_margin,
        "total_orders": total_orders,
        "unique_customers": unique_customers,
        "avg_order_value": avg_order_value,
        "rev_2024": rev_2024,
        "rev_2025": rev_2025,
        "yoy_growth": yoy_growth,
        "top_cat": top_cat,
        "top_cat_rev": top_cat_rev,
        "top_region": top_region,
        "top_region_rev": top_region_rev,
    }


def generate_visualizations(df: pd.DataFrame) -> None:
    """Create and save publication-quality charts in visualizations/."""
    print("\n[4/4] Generating visualizations...")

    # --- Chart 1: Monthly Revenue & Profit Trend (Line Plot) ---
    monthly = (
        df.groupby("Year_Month", as_index=False)[["Sales", "Profit"]]
        .sum()
        .sort_values("Year_Month")
    )
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(
        monthly["Year_Month"],
        monthly["Sales"] / 1e6,
        marker="o",
        linewidth=2.5,
        color=NAVY,
        label="Monthly Revenue (INR Millions)"
    )
    ax.plot(
        monthly["Year_Month"],
        monthly["Profit"] / 1e6,
        marker="s",
        linewidth=2.2,
        color=TEAL,
        linestyle="--",
        label="Monthly Profit (INR Millions)"
    )
    ax.fill_between(monthly["Year_Month"], monthly["Sales"] / 1e6, alpha=0.08, color=NAVY)

    # Annotate peak revenue month
    peak_idx = monthly["Sales"].idxmax()
    peak_month = monthly.loc[peak_idx, "Year_Month"]
    peak_val = monthly.loc[peak_idx, "Sales"] / 1e6
    ax.annotate(
        f"Peak: {peak_month}\nINR {peak_val:.2f}M",
        xy=(peak_month, peak_val),
        xytext=(-110, -25),
        textcoords="offset points",
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.5),
        fontsize=9.5,
        fontweight="bold",
        color=CORAL,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=CORAL, alpha=0.95)
    )

    ax.set_title("Monthly Revenue & Profit Trend (Jan 2024 - Dec 2025)", pad=14)
    ax.set_xlabel("Month")
    ax.set_ylabel("Amount (INR Millions)")
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("INR %.1fM"))
    plt.xticks(rotation=45, ha="right")
    ax.legend(frameon=True, loc="upper left")
    ax.grid(axis="x", visible=False)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, "01_monthly_revenue_trend.png"), dpi=220)
    plt.close()

    # --- Chart 2: Category Performance (Revenue & Profit Bar Chart) ---
    cat_summary = (
        df.groupby("Category", as_index=False)[["Sales", "Profit"]]
        .sum()
        .sort_values("Sales", ascending=False)
    )
    x = np.arange(len(cat_summary))
    width = 0.38

    fig, ax = plt.subplots(figsize=(11.5, 5.5))
    bars1 = ax.bar(x - width / 2, cat_summary["Sales"] / 1e6, width, label="Revenue", color=NAVY)
    bars2 = ax.bar(x + width / 2, cat_summary["Profit"] / 1e6, width, label="Profit", color=TEAL)

    for bar in bars1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}M",
                ha="center", va="bottom", fontsize=9, fontweight="bold", color=NAVY)
    for bar in bars2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}M",
                ha="center", va="bottom", fontsize=9, fontweight="bold", color=TEAL)

    ax.set_title("Revenue vs. Profit by Product Category (INR Millions)", pad=14)
    ax.set_xlabel("Product Category")
    ax.set_ylabel("Amount (INR Millions)")
    ax.set_xticks(x)
    ax.set_xticklabels(cat_summary["Category"], rotation=15, ha="right")
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("INR %.0fM"))
    ax.set_ylim(0, (cat_summary["Sales"].max() / 1e6) * 1.18)
    ax.legend(frameon=True)
    ax.grid(axis="x", visible=False)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, "02_category_revenue_profit.png"), dpi=220)
    plt.close()

    # --- Chart 3: Top 10 Sub-Categories by Revenue (Horizontal Bar Chart) ---
    top_subcats = (
        df.groupby("Sub_Category", as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=True)
        .tail(10)
    )
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    colors = [NAVY if i >= 7 else "#4A77A8" for i in range(len(top_subcats))]
    bars = ax.barh(top_subcats["Sub_Category"], top_subcats["Sales"] / 1e6, color=colors)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.8, bar.get_y() + bar.get_height() / 2, f"INR {w:.2f}M",
                va="center", ha="left", fontsize=9.5, fontweight="bold", color=SLATE)

    ax.set_title("Top 10 Sub-Categories by Total Revenue", pad=14)
    ax.set_xlabel("Total Revenue (INR Millions)")
    ax.set_ylabel("Sub-Category")
    ax.xaxis.set_major_formatter(mtick.FormatStrFormatter("INR %.0fM"))
    ax.set_xlim(0, (top_subcats["Sales"].max() / 1e6) * 1.22)
    ax.grid(axis="y", visible=False)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, "03_top_subcategories.png"), dpi=220)
    plt.close()

    # --- Chart 4: Revenue Heatmap by Region and Category ---
    region_cat_pivot = (
        df.pivot_table(index="Category", columns="Region", values="Sales", aggfunc="sum") / 1e6
    )
    region_cat_pivot = region_cat_pivot.loc[
        region_cat_pivot.sum(axis=1).sort_values(ascending=False).index,
        ["West", "South", "North", "East"]
    ]

    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    sns.heatmap(
        region_cat_pivot,
        annot=True,
        fmt=".2f",
        cmap="YlGnBu",
        linewidths=0.8,
        cbar_kws={"label": "Revenue (INR Millions)"},
        ax=ax
    )
    ax.set_title("Revenue Heatmap: Product Category vs. Region (INR Millions)", pad=14)
    ax.set_xlabel("Region")
    ax.set_ylabel("Product Category")
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, "04_region_category_heatmap.png"), dpi=220)
    plt.close()

    # --- Chart 5: Monthly Seasonality Heatmap (Year vs. Month) ---
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seasonality = (
        df.pivot_table(index="Year", columns="Month_Name", values="Sales", aggfunc="sum") / 1e6
    )[month_order]

    fig, ax = plt.subplots(figsize=(12, 3.8))
    sns.heatmap(
        seasonality,
        annot=True,
        fmt=".2f",
        cmap="Blues",
        linewidths=0.8,
        cbar_kws={"label": "Revenue (INR Millions)"},
        ax=ax
    )
    ax.set_title("Monthly Sales Seasonality Heatmap (2024 vs. 2025, INR Millions)", pad=14)
    ax.set_xlabel("Month")
    ax.set_ylabel("Year")
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, "05_monthly_seasonality_heatmap.png"), dpi=220)
    plt.close()

    # --- Chart 6: Discount Impact & Numeric Correlation Heatmap ---
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))

    # Left: Discount vs. Average Profit Margin
    disc_impact = (
        df.groupby("Discount", as_index=False)["Profit_Margin_Pct"]
        .mean()
        .sort_values("Discount")
    )
    disc_labels = [f"{int(d * 100)}%" for d in disc_impact["Discount"]]
    bar_colors = [TEAL if v >= 15 else (GOLD if v >= 5 else CORAL)
                  for v in disc_impact["Profit_Margin_Pct"]]
    bars = axes[0].bar(disc_labels, disc_impact["Profit_Margin_Pct"], color=bar_colors)
    for bar in bars:
        h = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2, h + 0.6, f"{h:.1f}%",
                     ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=SLATE)
    axes[0].set_title("Average Profit Margin by Discount Tier", pad=12)
    axes[0].set_xlabel("Discount Offered")
    axes[0].set_ylabel("Average Profit Margin (%)")
    axes[0].set_ylim(0, disc_impact["Profit_Margin_Pct"].max() * 1.18)
    axes[0].grid(axis="x", visible=False)

    # Right: Correlation Matrix Heatmap
    num_cols = ["Quantity", "Unit_Price", "Discount", "Sales", "Profit", "Profit_Margin_Pct"]
    corr = df[num_cols].corr()
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        vmin=-1,
        vmax=1,
        linewidths=0.6,
        ax=axes[1]
    )
    axes[1].set_title("Correlation Matrix of Sales & Profit Metrics", pad=12)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, "06_discount_and_correlation_analysis.png"), dpi=220)
    plt.close()

    print(f"      Saved 6 charts to: {VIZ_DIR}")


def main():
    raw_df = load_data(RAW_DATA_PATH)
    clean_df = clean_data(raw_df)
    print_kpi_summary(clean_df)
    generate_visualizations(clean_df)
    print("\nPipeline finished successfully.")


if __name__ == "__main__":
    main()
