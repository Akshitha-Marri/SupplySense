
import json
from pathlib import Path

import pandas as pd


# ============================================================
# SUPPLYSENSE - SUPPLY CHAIN RISK INTELLIGENCE
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "supplysense_cleaned.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "reports" / "risk"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MIN_GROUP_ITEMS = 100


def load_data():

    print("Loading SupplySense dataset...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    data = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Order Id",
        "Delivery Status",
        "Shipping Mode",
        "Market",
        "Order Region",
        "Order Country",
        "Product Card Id",
        "Product Name",
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
        "Order Profit Per Order",
        "order date (DateOrders)"
    ]

    missing = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    data["order date (DateOrders)"] = pd.to_datetime(
        data["order date (DateOrders)"],
        errors="coerce"
    )

    numeric_columns = [
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
        "Order Profit Per Order"
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    data = data.dropna(
        subset=[
            "Delivery Status",
            "order date (DateOrders)"
        ]
    ).copy()

    print(f"Records loaded: {len(data):,}")

    return data


def calculate_overall_metrics(data):

    print("\nCalculating overall delivery risk...")

    total_items = len(data)

    late_items = int(
        (data["Delivery Status"] == "Late delivery").sum()
    )

    cancelled_items = int(
        (data["Delivery Status"] == "Shipping canceled").sum()
    )

    eligible = data[
        data["Delivery Status"] != "Shipping canceled"
    ].copy()

    eligible_items = len(eligible)

    late_rate = (
        late_items / eligible_items * 100
        if eligible_items else 0
    )

    late_data = eligible[
        eligible["Delivery Status"] == "Late delivery"
    ]

    result = {
        "total_order_items": int(total_items),
        "eligible_delivery_items": int(eligible_items),
        "late_delivery_items": int(late_items),
        "cancelled_items": int(cancelled_items),
        "late_delivery_rate_pct": round(late_rate, 2),
        "late_delivery_distinct_orders": int(
            late_data["Order Id"].nunique()
        ),
        "average_actual_shipping_days": round(
            eligible["Days for shipping (real)"].mean(), 2
        ),
        "average_scheduled_shipping_days": round(
            eligible["Days for shipment (scheduled)"].mean(), 2
        ),
        "late_delivery_associated_profit": round(
            late_data["Order Profit Per Order"].sum(), 2
        )
    }

    return result


def calculate_group_risk(data, group_column):

    grouped = data.groupby(
        group_column,
        dropna=False
    )

    result = grouped.agg(
        total_items=("Order Id", "size"),
        distinct_orders=("Order Id", "nunique"),
        late_items=(
            "Delivery Status",
            lambda values: (values == "Late delivery").sum()
        ),
        cancelled_items=(
            "Delivery Status",
            lambda values: (values == "Shipping canceled").sum()
        ),
        avg_actual_shipping_days=(
            "Days for shipping (real)", "mean"
        ),
        avg_scheduled_shipping_days=(
            "Days for shipment (scheduled)", "mean"
        ),
        associated_profit=(
            "Order Profit Per Order", "sum"
        )
    ).reset_index()

    result["eligible_items"] = (
        result["total_items"] - result["cancelled_items"]
    )

    result["late_delivery_rate_pct"] = (
        result["late_items"]
        / result["eligible_items"].replace(0, pd.NA)
        * 100
    )

    result["late_delivery_rate_pct"] = (
        result["late_delivery_rate_pct"].fillna(0)
    )

    result["late_associated_profit"] = (
        data[data["Delivery Status"] == "Late delivery"]
        .groupby(group_column)["Order Profit Per Order"]
        .sum()
        .reindex(result[group_column])
        .fillna(0)
        .values
    )

    result = result[
        result["eligible_items"] >= MIN_GROUP_ITEMS
    ].copy()

    result = result.sort_values(
        ["late_delivery_rate_pct", "late_items"],
        ascending=[False, False]
    )

    return result.round(2)


def calculate_monthly_trends(data):

    print("\nCalculating monthly delivery trends...")

    eligible = data[
        data["Delivery Status"] != "Shipping canceled"
    ].copy()

    eligible["month"] = (
        eligible["order date (DateOrders)"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly = eligible.groupby("month").agg(
        total_items=("Order Id", "size"),
        distinct_orders=("Order Id", "nunique"),
        late_items=(
            "Delivery Status",
            lambda values: (values == "Late delivery").sum()
        ),
        avg_actual_shipping_days=(
            "Days for shipping (real)", "mean"
        ),
        avg_scheduled_shipping_days=(
            "Days for shipment (scheduled)", "mean"
        )
    ).reset_index()

    monthly["late_delivery_rate_pct"] = (
        monthly["late_items"]
        / monthly["total_items"]
        * 100
    )

    return monthly.round(2)


def save_csv(data, filename):

    output_file = OUTPUT_DIR / filename

    data.to_csv(
        output_file,
        index=False
    )

    print(f"Created: {output_file.name}")


def main():

    print("=" * 65)
    print("SUPPLYSENSE - SUPPLY CHAIN RISK INTELLIGENCE")
    print("=" * 65)

    data = load_data()

    # Canceled shipments are excluded from late-rate
    # denominators, but their counts remain visible.
    eligible = data[
        data["Delivery Status"] != "Shipping canceled"
    ].copy()

    print("\n1. Overall delivery risk")

    overall = calculate_overall_metrics(data)

    for key, value in overall.items():
        print(f"{key}: {value:,}")

    print("\n2. Shipping mode risk")

    shipping_risk = calculate_group_risk(
        data, "Shipping Mode"
    )

    print(
        shipping_risk.to_string(index=False)
    )

    print("\n3. Market risk")

    market_risk = calculate_group_risk(
        data, "Market"
    )

    print(
        market_risk.to_string(index=False)
    )

    print("\n4. Regional risk")

    regional_risk = calculate_group_risk(
        data, "Order Region"
    )

    print(
        regional_risk.head(15).to_string(index=False)
    )

    print("\n5. Country risk")

    country_risk = calculate_group_risk(
        data, "Order Country"
    )

    print(
        country_risk.head(15).to_string(index=False)
    )

    print("\n6. Product delivery risk")

    product_risk = calculate_group_risk(
        data, "Product Name"
    )

    print(
        product_risk.head(15).to_string(index=False)
    )

    print("\n7. Monthly delivery trends")

    monthly_trends = calculate_monthly_trends(data)

    print(
        monthly_trends.tail(12).to_string(index=False)
    )

    # Save analysis outputs.
    save_csv(
        shipping_risk,
        "shipping_mode_risk.csv"
    )

    save_csv(
        market_risk,
        "market_delivery_risk.csv"
    )

    save_csv(
        regional_risk,
        "regional_delivery_risk.csv"
    )

    save_csv(
        country_risk,
        "country_delivery_risk.csv"
    )

    save_csv(
        product_risk,
        "product_delivery_risk.csv"
    )

    save_csv(
        monthly_trends,
        "monthly_delivery_trends.csv"
    )

    summary = {
        "project": "SupplySense",
        "module": "Supply Chain Risk Intelligence",
        "overall_metrics": overall,
        "methodology": {
            "late_delivery_definition":
                "Delivery Status equals Late delivery",
            "cancelled_shipments":
                "Excluded from late-delivery rate denominators",
            "minimum_group_items": MIN_GROUP_ITEMS,
            "profit_interpretation":
                "Profit associated with late-delivery items; "
                "not a measured financial loss caused by delays."
        }
    }

    summary_file = (
        OUTPUT_DIR / "supply_chain_risk_summary.json"
    )

    with open(
        summary_file,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            summary,
            file,
            indent=4
        )

    print(f"\nCreated: {summary_file.name}")

    print("\nSUPPLY CHAIN RISK ANALYSIS COMPLETED!")
    print(f"Reports saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
