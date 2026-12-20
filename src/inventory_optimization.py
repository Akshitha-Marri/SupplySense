
import json
from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# SUPPLYSENSE - INVENTORY OPTIMIZATION & REORDER INTELLIGENCE
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "supplysense_cleaned.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "reports" / "inventory"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# CONFIGURABLE SIMULATION ASSUMPTIONS
# ------------------------------------------------------------

HISTORICAL_CUTOFF = "2017-09-30"

SUPPLIER_LEAD_TIME_DAYS = 7
SERVICE_LEVEL = 0.95

# Revised assumption to create a more useful scenario.
STARTING_STOCK_COVERAGE_DAYS = 8.5

TARGET_STOCK_COVERAGE_DAYS = 30

DAYS_PER_MONTH = 30
MIN_ACTIVE_MONTHS = 24

SERVICE_LEVEL_Z = 1.645


def load_data():

    print("Loading SupplySense dataset...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    data = pd.read_csv(INPUT_FILE)

    date_column = "order date (DateOrders)"

    data[date_column] = pd.to_datetime(
        data[date_column],
        errors="coerce"
    )

    data = data.dropna(subset=[date_column])

    # Include every record on September 30,
    # including orders placed later in the day.
    cutoff_exclusive = (
        pd.Timestamp(HISTORICAL_CUTOFF)
        + pd.Timedelta(days=1)
    )

    data = data[
        data[date_column] < cutoff_exclusive
    ].copy()

    if data.empty:
        raise ValueError(
            "No historical records found in the selected period."
        )

    print(f"Records loaded: {len(data):,}")

    return data


def calculate_monthly_demand(data):

    print("\nCalculating monthly product demand...")

    date_column = "order date (DateOrders)"

    data["month"] = (
        data[date_column]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_demand = data.pivot_table(
        index=["Product Card Id", "Product Name"],
        columns="month",
        values="Order Item Quantity",
        aggfunc="sum",
        fill_value=0
    )

    expected_months = pd.period_range(
        start="2015-01",
        end="2017-09",
        freq="M"
    ).astype(str)

    monthly_demand = monthly_demand.reindex(
        columns=expected_months,
        fill_value=0
    )

    print(
        f"Historical months analysed: "
        f"{len(monthly_demand.columns)}"
    )

    print(
        f"Unique products analysed: "
        f"{len(monthly_demand)}"
    )

    return monthly_demand


def calculate_inventory_metrics(monthly_demand):

    print("\nCalculating inventory metrics...")

    summary = pd.DataFrame(index=monthly_demand.index)

    summary["total_units"] = monthly_demand.sum(axis=1)

    summary["active_months"] = (
        monthly_demand > 0
    ).sum(axis=1)

    summary["avg_monthly_demand"] = (
        monthly_demand.mean(axis=1)
    )

    summary["std_monthly_demand"] = (
        monthly_demand.std(axis=1)
    )

    summary["max_monthly_demand"] = (
        monthly_demand.max(axis=1)
    )

    summary["demand_cv"] = (
        summary["std_monthly_demand"]
        / summary["avg_monthly_demand"].replace(0, np.nan)
    )

    summary = summary.reset_index()

    summary["avg_daily_demand"] = (
        summary["avg_monthly_demand"]
        / DAYS_PER_MONTH
    )

    # Estimated safety stock based on historical
    # monthly demand variability and assumed lead time.
    summary["safety_stock"] = (
        SERVICE_LEVEL_Z
        * summary["std_monthly_demand"]
        * np.sqrt(
            SUPPLIER_LEAD_TIME_DAYS / DAYS_PER_MONTH
        )
    )

    summary["lead_time_demand"] = (
        summary["avg_daily_demand"]
        * SUPPLIER_LEAD_TIME_DAYS
    )

    summary["reorder_point"] = (
        summary["lead_time_demand"]
        + summary["safety_stock"]
    )

    # Simulated stock, not actual warehouse inventory.
    summary["simulated_on_hand"] = (
        summary["avg_daily_demand"]
        * STARTING_STOCK_COVERAGE_DAYS
    )

    summary["target_inventory"] = (
        summary["avg_daily_demand"]
        * TARGET_STOCK_COVERAGE_DAYS
        + summary["safety_stock"]
    )

    summary["demand_segment"] = np.where(
        summary["active_months"] >= MIN_ACTIVE_MONTHS,
        "Regular Demand",
        "Intermittent / Limited History"
    )

    summary["reorder_status"] = "Manual Review"

    regular_mask = (
        summary["demand_segment"] == "Regular Demand"
    )

    reorder_mask = (
        regular_mask
        & (
            summary["simulated_on_hand"]
            <= summary["reorder_point"]
        )
    )

    summary.loc[
        regular_mask & ~reorder_mask,
        "reorder_status"
    ] = "Stock Above Reorder Point"

    summary.loc[
        reorder_mask,
        "reorder_status"
    ] = "Reorder Required"

    summary["suggested_replenishment_qty"] = 0

    summary.loc[
        reorder_mask,
        "suggested_replenishment_qty"
    ] = np.ceil(
        summary.loc[
            reorder_mask,
            "target_inventory"
        ]
        - summary.loc[
            reorder_mask,
            "simulated_on_hand"
        ]
    ).clip(lower=0)

    return summary


def generate_summary(recommendations):

    regular = recommendations[
        recommendations["demand_segment"] == "Regular Demand"
    ]

    intermittent = recommendations[
        recommendations["demand_segment"]
        == "Intermittent / Limited History"
    ]

    reorder_required = recommendations[
        recommendations["reorder_status"] == "Reorder Required"
    ]

    result = {
        "project": "SupplySense",
        "module": "Inventory Optimization and Reorder Intelligence",
        "historical_period": {
            "start": "2015-01-01",
            "end": HISTORICAL_CUTOFF
        },
        "scenario_assumptions": {
            "supplier_lead_time_days": SUPPLIER_LEAD_TIME_DAYS,
            "service_level": SERVICE_LEVEL,
            "starting_stock_coverage_days":
                STARTING_STOCK_COVERAGE_DAYS,
            "target_stock_coverage_days":
                TARGET_STOCK_COVERAGE_DAYS,
            "minimum_active_months": MIN_ACTIVE_MONTHS
        },
        "product_metrics": {
            "total_products": int(len(recommendations)),
            "regular_demand_products": int(len(regular)),
            "intermittent_or_limited_history_products":
                int(len(intermittent)),
            "products_requiring_reorder": int(len(reorder_required)),
            "products_above_reorder_point": int(
                (
                    regular["reorder_status"]
                    == "Stock Above Reorder Point"
                ).sum()
            ),
            "total_suggested_replenishment_units": int(
                reorder_required[
                    "suggested_replenishment_qty"
                ].sum()
            )
        },
        "important_note": (
            "Inventory quantities are simulated using configurable "
            "assumptions. They are not actual warehouse stock records."
        )
    }

    return result


def main():

    print("=" * 65)
    print("SUPPLYSENSE - INVENTORY OPTIMIZATION")
    print("=" * 65)

    data = load_data()

    monthly_demand = calculate_monthly_demand(data)

    recommendations = calculate_inventory_metrics(
        monthly_demand
    )

    recommendations = recommendations.sort_values(
        by=["reorder_status", "total_units"],
        ascending=[True, False]
    )

    output_csv = (
        OUTPUT_DIR / "inventory_recommendations.csv"
    )

    recommendations.to_csv(
        output_csv,
        index=False
    )

    summary = generate_summary(recommendations)

    output_json = (
        OUTPUT_DIR / "inventory_optimization_summary.json"
    )

    with open(output_json, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\nINVENTORY OPTIMIZATION RESULTS")
    print("-" * 65)

    for key, value in summary["product_metrics"].items():
        print(f"{key}: {value:,}")

    print("\nTOP 10 REORDER RECOMMENDATIONS")

    display_columns = [
        "Product Card Id",
        "Product Name",
        "avg_monthly_demand",
        "demand_cv",
        "safety_stock",
        "reorder_point",
        "simulated_on_hand",
        "suggested_replenishment_qty",
        "reorder_status"
    ]

    print(
        recommendations[
            recommendations["reorder_status"]
            == "Reorder Required"
        ][display_columns]
        .head(10)
        .round(2)
        .to_string(index=False)
    )

    print("\nOUTPUT FILES")
    print(f"1. {output_csv}")
    print(f"2. {output_json}")

    print("\nSCENARIO ASSUMPTIONS")
    print(f"Supplier lead time: {SUPPLIER_LEAD_TIME_DAYS} days")
    print(f"Target service level: {SERVICE_LEVEL:.0%}")
    print(
        "Simulated starting stock coverage: "
        f"{STARTING_STOCK_COVERAGE_DAYS} days"
    )
    print(
        "Target inventory coverage: "
        f"{TARGET_STOCK_COVERAGE_DAYS} days"
    )

    print("\nIMPORTANT:")
    print(
        "These recommendations are scenario simulations, "
        "not actual warehouse inventory decisions."
    )

    print("\nInventory optimization completed successfully!")


if __name__ == "__main__":
    main()
