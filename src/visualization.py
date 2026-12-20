
"""
SupplySense - Data Visualization Module

Creates professional analytical charts from the cleaned
DataCo supply-chain dataset.

Output:
    reports/figures/
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from data_loader import load_data, validate_data


# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------
# VISUALIZATION SETTINGS
# ---------------------------------------------------------

plt.rcParams.update({
    "figure.figsize": (12, 7),
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "font.size": 10,
    "axes.titlesize": 16,
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


# ---------------------------------------------------------
# HELPER FUNCTION
# ---------------------------------------------------------

def save_chart(fig, filename):
    """Save a chart as a high-resolution PNG."""
    output_path = FIGURES_DIR / filename

    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)

    print(f"Created: {output_path.name}")


# ---------------------------------------------------------
# 1. MONTHLY SALES TREND
# ---------------------------------------------------------

def plot_monthly_sales(df):
    monthly_sales = (
        df.set_index("order date (DateOrders)")
        .resample("ME")["Sales"]
        .sum()
    )

    fig, ax = plt.subplots()

    ax.plot(
        monthly_sales.index,
        monthly_sales.values,
        marker="o",
        linewidth=2,
        markersize=4,
    )

    ax.set_title("SupplySense - Monthly Sales Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales ($)")
    ax.grid(axis="y", alpha=0.3)

    save_chart(fig, "01_monthly_sales_trend.png")


# ---------------------------------------------------------
# 2. TOP 10 PRODUCT CATEGORIES
# ---------------------------------------------------------

def plot_category_performance(df):
    category_sales = (
        df.groupby("Category Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    fig, ax = plt.subplots()

    category_sales.plot(
        kind="barh",
        ax=ax,
    )

    ax.set_title("Top 10 Product Categories by Sales")
    ax.set_xlabel("Total Sales ($)")
    ax.set_ylabel("Product Category")
    ax.grid(axis="x", alpha=0.3)

    save_chart(fig, "02_top_categories_sales.png")


# ---------------------------------------------------------
# 3. MARKET SALES PERFORMANCE
# ---------------------------------------------------------

def plot_market_performance(df):
    market_sales = (
        df.groupby("Market")["Sales"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots()

    market_sales.plot(
        kind="bar",
        ax=ax,
    )

    ax.set_title("Sales Performance by Market")
    ax.set_xlabel("Market")
    ax.set_ylabel("Total Sales ($)")
    ax.tick_params(axis="x", rotation=30)
    ax.grid(axis="y", alpha=0.3)

    save_chart(fig, "03_market_sales.png")


# ---------------------------------------------------------
# 4. TOP 10 REGIONS BY SALES
# ---------------------------------------------------------

def plot_region_performance(df):
    region_sales = (
        df.groupby("Order Region")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    fig, ax = plt.subplots()

    region_sales.plot(
        kind="barh",
        ax=ax,
    )

    ax.set_title("Top 10 Regions by Sales")
    ax.set_xlabel("Total Sales ($)")
    ax.set_ylabel("Region")
    ax.grid(axis="x", alpha=0.3)

    save_chart(fig, "04_top_regions_sales.png")


# ---------------------------------------------------------
# 5. DELIVERY STATUS DISTRIBUTION
# ---------------------------------------------------------

def plot_delivery_status(df):
    status_counts = df["Delivery Status"].value_counts()

    fig, ax = plt.subplots()

    status_counts.plot(
        kind="bar",
        ax=ax,
    )

    ax.set_title("Supply Chain - Delivery Status Distribution")
    ax.set_xlabel("Delivery Status")
    ax.set_ylabel("Number of Order Items")
    ax.tick_params(axis="x", rotation=25)
    ax.grid(axis="y", alpha=0.3)

    for container in ax.containers:
        ax.bar_label(container, fmt="%.0f", padding=3)

    save_chart(fig, "05_delivery_status.png")


# ---------------------------------------------------------
# 6. SHIPPING MODE PERFORMANCE
# ---------------------------------------------------------

def plot_shipping_performance(df):
    eligible = df[df["Delivery Status"] != "Shipping canceled"].copy()

    shipping_performance = (
        eligible.groupby("Shipping Mode")
        .agg(
            actual_days=("Days for shipping (real)", "mean"),
            scheduled_days=("Days for shipment (scheduled)", "mean"),
        )
        .sort_values("actual_days")
    )

    fig, ax = plt.subplots()

    shipping_performance.plot(
        kind="bar",
        ax=ax,
    )

    ax.set_title("Actual vs Scheduled Shipping Time")
    ax.set_xlabel("Shipping Mode")
    ax.set_ylabel("Average Shipping Days")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(["Actual Shipping Days", "Scheduled Shipping Days"])
    ax.grid(axis="y", alpha=0.3)

    save_chart(fig, "06_shipping_performance.png")


# ---------------------------------------------------------
# 7. TOP 10 CATEGORIES BY PROFIT
# ---------------------------------------------------------

def plot_category_profitability(df):
    category_profit = (
        df.groupby("Category Name")["Order Profit Per Order"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    fig, ax = plt.subplots()

    category_profit.plot(
        kind="barh",
        ax=ax,
    )

    ax.set_title("Top 10 Product Categories by Profit")
    ax.set_xlabel("Total Profit ($)")
    ax.set_ylabel("Product Category")
    ax.grid(axis="x", alpha=0.3)

    save_chart(fig, "07_category_profitability.png")


# ---------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------

def main():
    print("=" * 65)
    print("SUPPLYSENSE - DATA VISUALIZATION")
    print("=" * 65)

    print("\nLoading cleaned dataset...")

    df = load_data()
    validate_data(df)

    print("Dataset loaded and validated successfully!")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")

    print("\nGenerating analytical visualizations...\n")

    plot_monthly_sales(df)
    plot_category_performance(df)
    plot_market_performance(df)
    plot_region_performance(df)
    plot_delivery_status(df)
    plot_shipping_performance(df)
    plot_category_profitability(df)

    print("\n" + "=" * 65)
    print("VISUALIZATION COMPLETED SUCCESSFULLY!")
    print("=" * 65)

    print(f"\nAll charts saved in: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
