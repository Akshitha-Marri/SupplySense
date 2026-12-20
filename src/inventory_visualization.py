
import re
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "reports"
    / "inventory"
    / "inventory_recommendations.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "reports"
    / "inventory"
    / "figures"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def safe_filename(value):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(value).lower()
    ).strip("_")


def save_figure(filename):
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()
    print(f"Created: {filename}")


def load_data():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Inventory recommendations not found. "
            "Run inventory_optimization.py first."
        )

    return pd.read_csv(INPUT_FILE)


def plot_inventory_status(data):

    counts = (
        data["reorder_status"]
        .value_counts()
    )

    plt.figure(figsize=(9, 6))

    plt.bar(
        counts.index,
        counts.values
    )

    plt.title("Inventory Reorder Status")
    plt.xlabel("Inventory Status")
    plt.ylabel("Number of Products")
    plt.xticks(rotation=15, ha="right")

    save_figure("01_inventory_reorder_status.png")


def plot_demand_segments(data):

    counts = (
        data["demand_segment"]
        .value_counts()
    )

    plt.figure(figsize=(8, 6))

    plt.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Product Demand Segmentation")

    save_figure("02_demand_segmentation.png")


def plot_top_replenishment(data):

    reorder = data[
        data["reorder_status"] == "Reorder Required"
    ].nlargest(
        10,
        "suggested_replenishment_qty"
    )

    reorder = reorder.sort_values(
        "suggested_replenishment_qty"
    )

    plt.figure(figsize=(12, 7))

    plt.barh(
        reorder["Product Name"],
        reorder["suggested_replenishment_qty"]
    )

    plt.title("Top 10 Products by Suggested Replenishment")
    plt.xlabel("Suggested Replenishment Units")
    plt.ylabel("Product")

    save_figure("03_top_replenishment_products.png")


def plot_demand_variability(data):

    regular = data[
        data["demand_segment"] == "Regular Demand"
    ]

    plt.figure(figsize=(10, 6))

    plt.scatter(
        regular["avg_monthly_demand"],
        regular["demand_cv"],
        alpha=0.75
    )

    plt.title("Monthly Demand vs Demand Variability")
    plt.xlabel("Average Monthly Demand (Units)")
    plt.ylabel("Demand Coefficient of Variation")

    save_figure("04_demand_variability.png")


def plot_stock_vs_reorder_point(data):

    regular = data[
        data["demand_segment"] == "Regular Demand"
    ].copy()

    regular = regular.sort_values(
        "avg_monthly_demand",
        ascending=False
    ).head(15)

    regular = regular.sort_values(
        "avg_monthly_demand"
    )

    positions = range(len(regular))

    plt.figure(figsize=(12, 7))

    plt.barh(
        [str(x) for x in positions],
        regular["simulated_on_hand"],
        label="Simulated On-hand Stock"
    )

    plt.scatter(
        regular["reorder_point"],
        [str(x) for x in positions],
        label="Reorder Point",
        marker="D"
    )

    plt.yticks(
        list(positions),
        regular["Product Name"]
    )

    plt.title("Simulated Stock vs Reorder Point")
    plt.xlabel("Units")
    plt.ylabel("Product")
    plt.legend()

    save_figure("05_stock_vs_reorder_point.png")


def plot_replenishment_by_segment(data):

    reorder = data[
        data["reorder_status"] == "Reorder Required"
    ]

    totals = (
        reorder.groupby("demand_segment")[
            "suggested_replenishment_qty"
        ].sum()
    )

    plt.figure(figsize=(9, 6))

    plt.bar(
        totals.index,
        totals.values
    )

    plt.title("Suggested Replenishment by Demand Segment")
    plt.xlabel("Demand Segment")
    plt.ylabel("Suggested Replenishment Units")
    plt.xticks(rotation=10, ha="right")

    save_figure("06_replenishment_by_segment.png")


def main():

    print("=" * 65)
    print("SUPPLYSENSE - INVENTORY VISUALIZATION")
    print("=" * 65)

    data = load_data()

    print(f"Loaded {len(data)} product records.")

    plot_inventory_status(data)
    plot_demand_segments(data)
    plot_top_replenishment(data)
    plot_demand_variability(data)
    plot_stock_vs_reorder_point(data)
    plot_replenishment_by_segment(data)

    print("\nInventory visualizations completed!")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
