
from pathlib import Path
import json

import pandas as pd

from data_loader import load_data, validate_data


# =====================================================
# SUPPLYSENSE - EXPLORATORY DATA ANALYSIS
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

REPORTS_DIR = PROJECT_ROOT / "reports"
EDA_REPORT_PATH = REPORTS_DIR / "exploratory_analysis.json"


def analyze_sales(df):
    """Analyze overall sales and revenue performance."""

    order_sales = df.groupby("Order Id")["Sales"].sum()

    return {
        "total_sales": round(float(df["Sales"].sum()), 2),
        "average_sales_per_item": round(float(df["Sales"].mean()), 2),
        "median_sales_per_item": round(float(df["Sales"].median()), 2),
        "total_quantity_sold": int(df["Order Item Quantity"].sum()),
        "average_order_value": round(float(order_sales.mean()), 2),
        "total_orders": int(df["Order Id"].nunique()),
    }


def analyze_product_performance(df):
    """Identify high-performing product categories."""

    return (
        df.groupby("Category Name")
        .agg(
            total_sales=("Sales", "sum"),
            total_quantity=("Order Item Quantity", "sum"),
            order_items=("Order Item Id", "nunique"),
        )
        .sort_values("total_sales", ascending=False)
        .round(2)
    )


def analyze_geographical_performance(df):
    """Analyze sales across markets and regions."""

    market_sales = (
        df.groupby("Market")
        .agg(
            total_sales=("Sales", "sum"),
            total_orders=("Order Id", "nunique"),
        )
        .sort_values("total_sales", ascending=False)
        .round(2)
    )

    region_sales = (
        df.groupby("Order Region")
        .agg(
            total_sales=("Sales", "sum"),
            total_orders=("Order Id", "nunique"),
        )
        .sort_values("total_sales", ascending=False)
        .round(2)
    )

    return market_sales, region_sales


def analyze_delivery_performance(df):
    """Analyze delivery performance excluding canceled shipments."""

    eligible = df[
        df["Delivery Status"] != "Shipping canceled"
    ].copy()

    late_items = int(
        (eligible["Delivery Status"] == "Late delivery").sum()
    )

    eligible_items = len(eligible)

    late_percentage = (
        late_items / eligible_items * 100
        if eligible_items else 0
    )

    shipping_analysis = (
        df.groupby("Shipping Mode")
        .agg(
            average_actual_days=("Days for shipping (real)", "mean"),
            average_scheduled_days=(
                "Days for shipment (scheduled)", "mean"
            ),
            total_order_items=("Order Item Id", "nunique"),
            late_order_items=(
                "Delivery Status",
                lambda values: (values == "Late delivery").sum()
            ),
        )
    )

    shipping_analysis["late_delivery_percentage"] = (
        shipping_analysis["late_order_items"]
        / shipping_analysis["total_order_items"]
        * 100
    )

    summary = {
        "total_order_items": int(len(df)),
        "canceled_order_items": int(
            (df["Delivery Status"] == "Shipping canceled").sum()
        ),
        "eligible_order_items": int(eligible_items),
        "late_order_items": int(late_items),
        "late_delivery_percentage": round(late_percentage, 2),
        "average_actual_shipping_days": round(
            float(eligible["Days for shipping (real)"].mean()), 2
        ),
        "average_scheduled_shipping_days": round(
            float(eligible["Days for shipment (scheduled)"].mean()), 2
        ),
    }

    return summary, shipping_analysis.round(2)


def analyze_profitability(df):
    """Analyze item-level and order-level profitability."""

    order_profit = (
        df.groupby("Order Id")["Order Profit Per Order"].sum()
    )

    return {
        "total_profit": round(
            float(df["Order Profit Per Order"].sum()), 2
        ),
        "average_profit_per_item": round(
            float(df["Order Profit Per Order"].mean()), 2
        ),
        "average_profit_per_order": round(
            float(order_profit.mean()), 2
        ),
        "average_profit_ratio": round(
            float(df["Order Item Profit Ratio"].mean()), 4
        ),
        "negative_profit_items": int(
            (df["Order Profit Per Order"] < 0).sum()
        ),
        "negative_profit_orders": int(
            (order_profit < 0).sum()
        ),
    }


def analyze_monthly_trends(df):
    """Analyze monthly sales and order trends."""

    monthly = (
        df.groupby(["order_year", "order_month"])
        .agg(
            total_sales=("Sales", "sum"),
            total_orders=("Order Id", "nunique"),
            total_quantity=("Order Item Quantity", "sum"),
        )
        .reset_index()
        .sort_values(["order_year", "order_month"])
    )

    monthly["month"] = pd.to_datetime(
        monthly["order_year"].astype(str)
        + "-"
        + monthly["order_month"].astype(str)
        + "-01"
    )

    monthly["total_sales"] = monthly["total_sales"].round(2)

    return monthly


def save_dataframe(df, filename):
    """Save analysis results as CSV reports."""

    output_path = REPORTS_DIR / filename

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8"
    )

    print(f"Generated: {output_path.name}")


def save_json_report(report):
    """Save the EDA summary as JSON."""

    with open(
        EDA_REPORT_PATH,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print(f"Generated: {EDA_REPORT_PATH.name}")


def main():
    print("=" * 65)
    print("SUPPLYSENSE - EXPLORATORY DATA ANALYSIS")
    print("=" * 65)

    df = load_data()
    validate_data(df)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("\n1. Analyzing sales...")
    sales = analyze_sales(df)

    print("\n2. Analyzing product performance...")
    category_sales = analyze_product_performance(df)

    print("\n3. Analyzing geographical performance...")
    market_sales, region_sales = analyze_geographical_performance(df)

    print("\n4. Analyzing delivery performance...")
    delivery_summary, shipping_analysis = analyze_delivery_performance(df)

    print("\n5. Analyzing profitability...")
    profitability = analyze_profitability(df)

    print("\n6. Analyzing monthly trends...")
    monthly_trends = analyze_monthly_trends(df)

    report = {
        "sales": sales,
        "delivery": delivery_summary,
        "profitability": profitability,
    }

    save_dataframe(
        category_sales.reset_index(),
        "category_performance.csv"
    )

    save_dataframe(
        market_sales.reset_index(),
        "market_performance.csv"
    )

    save_dataframe(
        region_sales.reset_index(),
        "region_performance.csv"
    )

    save_dataframe(
        shipping_analysis.reset_index(),
        "shipping_performance.csv"
    )

    save_dataframe(
        monthly_trends,
        "monthly_sales_trends.csv"
    )

    save_json_report(report)

    print("\n" + "=" * 65)
    print("SUPPLYSENSE - CORRECTED EDA SUMMARY")
    print("=" * 65)

    print("\nSALES PERFORMANCE")
    print("-" * 45)
    for key, value in sales.items():
        print(f"{key}: {value}")

    print("\nDELIVERY PERFORMANCE")
    print("-" * 45)
    for key, value in delivery_summary.items():
        print(f"{key}: {value}")

    print("\nPROFITABILITY")
    print("-" * 45)
    for key, value in profitability.items():
        print(f"{key}: {value}")

    print("\nTOP 5 PRODUCT CATEGORIES")
    print(category_sales.head(5))

    print("\nTOP 5 MARKETS")
    print(market_sales.head(5))

    print("\nTOP 5 REGIONS")
    print(region_sales.head(5))

    print("\nEDA COMPLETED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    main()
