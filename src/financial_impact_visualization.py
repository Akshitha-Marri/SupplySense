
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# ============================================================
# SUPPLYSENSE - FINANCIAL IMPACT VISUALIZATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_DIR = PROJECT_ROOT / "reports" / "financial_impact"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "financial_impact" / "charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    print("Loading financial impact reports...")

    market_df = pd.read_csv(
        INPUT_DIR / "market_financial_impact.csv"
    )

    category_df = pd.read_csv(
        INPUT_DIR / "product_financial_impact.csv"
    )

    scenario_df = pd.read_csv(
        INPUT_DIR / "financial_improvement_scenarios.csv"
    )

    print("Financial reports loaded successfully!")

    return market_df, category_df, scenario_df


def create_market_revenue_profit_chart(market_df):
    print("\nCreating market revenue and profit chart...")

    df = market_df.sort_values(
        "total_revenue", ascending=False
    )

    fig, ax1 = plt.subplots(figsize=(12, 7))

    x = np.arange(len(df))
    width = 0.35

    revenue_bars = ax1.bar(
        x - width / 2,
        df["total_revenue"] / 1_000_000,
        width,
        label="Revenue",
    )

    ax1.set_xlabel("Market")
    ax1.set_ylabel("Revenue ($ Millions)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(df["Market"], rotation=20)
    ax1.set_title("Revenue and Profit by Market")
    ax1.grid(axis="y", alpha=0.25)

    ax2 = ax1.twinx()

    profit_bars = ax2.bar(
        x + width / 2,
        df["total_profit"] / 1_000_000,
        width,
        label="Profit",
        hatch="//",
    )

    ax2.set_ylabel("Profit ($ Millions)")

    ax1.legend(
        [revenue_bars, profit_bars],
        ["Revenue", "Profit"],
        loc="upper right",
    )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "market_revenue_profit.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Saved: market_revenue_profit.png")


def create_market_exposure_chart(market_df):
    print("\nCreating market profit exposure chart...")

    df = market_df.sort_values(
        "estimated_profit_exposure",
        ascending=True,
    )

    fig, ax = plt.subplots(figsize=(11, 7))

    bars = ax.barh(
        df["Market"],
        df["estimated_profit_exposure"],
    )

    ax.set_title(
        "Estimated Profit Exposure by Market",
        fontsize=15,
    )

    ax.set_xlabel("Estimated Profit Exposure ($)")
    ax.set_ylabel("Market")

    ax.grid(axis="x", alpha=0.25)

    for bar in bars:
        width = bar.get_width()

        ax.text(
            width,
            bar.get_y() + bar.get_height() / 2,
            f" ${width:,.0f}",
            va="center",
        )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "market_profit_exposure.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Saved: market_profit_exposure.png")


def create_category_exposure_chart(category_df):
    print("\nCreating product category exposure chart...")

    df = category_df.nlargest(
        10,
        "estimated_profit_exposure",
    ).sort_values(
        "estimated_profit_exposure",
        ascending=True,
    )

    fig, ax = plt.subplots(figsize=(12, 8))

    bars = ax.barh(
        df["Category Name"],
        df["estimated_profit_exposure"],
    )

    ax.set_title(
        "Top 10 Product Categories by Estimated Profit Exposure",
        fontsize=14,
    )

    ax.set_xlabel("Estimated Profit Exposure ($)")
    ax.set_ylabel("Product Category")

    ax.grid(axis="x", alpha=0.25)

    for bar in bars:
        width = bar.get_width()

        ax.text(
            width,
            bar.get_y() + bar.get_height() / 2,
            f" ${width:,.0f}",
            va="center",
        )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "category_profit_exposure.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Saved: category_profit_exposure.png")


def create_improvement_scenarios_chart(scenario_df):
    print("\nCreating improvement scenarios chart...")

    df = scenario_df.sort_values(
        "improvement_percentage"
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    bars = ax.bar(
        df["improvement_percentage"].astype(str) + "%",
        df["illustrative_exposure_reduction"],
    )

    ax.set_title(
        "Illustrative Financial Improvement Scenarios",
        fontsize=14,
    )

    ax.set_xlabel("Assumed Reduction in Associated Exposure")
    ax.set_ylabel("Illustrative Exposure Reduction ($)")

    ax.grid(axis="y", alpha=0.25)

    for bar in bars:
        height = bar.get_height()

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"${height:,.0f}",
            ha="center",
            va="bottom",
        )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "financial_improvement_scenarios.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Saved: financial_improvement_scenarios.png")


def main():
    print("=" * 65)
    print("SUPPLYSENSE - FINANCIAL IMPACT VISUALIZATION")
    print("=" * 65)

    market_df, category_df, scenario_df = load_data()

    create_market_revenue_profit_chart(market_df)

    create_market_exposure_chart(market_df)

    create_category_exposure_chart(category_df)

    create_improvement_scenarios_chart(scenario_df)

    print("\n" + "=" * 65)
    print("FINANCIAL VISUALIZATION COMPLETED SUCCESSFULLY!")
    print(f"Charts saved in: {OUTPUT_DIR}")
    print("=" * 65)


if __name__ == "__main__":
    main()
