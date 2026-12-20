
"""
SUPPLYSENSE - DEMAND FORECAST VISUALIZATION

Creates:
1. Historical vs forecast demand by category
2. Combined demand forecast
3. Model accuracy comparison (RMSE and WAPE)
4. Category-wise forecast contribution
"""

from pathlib import Path
import re

import matplotlib.pyplot as plt
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FORECAST_DIR = PROJECT_ROOT / "reports" / "forecasting"
FIGURE_DIR = FORECAST_DIR / "figures"

HISTORY_PATH = FORECAST_DIR / "monthly_demand_history.csv"
FORECAST_PATH = FORECAST_DIR / "demand_forecast.csv"
EVALUATION_PATH = FORECAST_DIR / "forecast_model_evaluation.csv"


def load_forecasting_reports():
    print("\n1. LOADING FORECASTING REPORTS")

    for path in [HISTORY_PATH, FORECAST_PATH, EVALUATION_PATH]:
        if not path.exists():
            raise FileNotFoundError(f"Required report not found: {path}")

    history = pd.read_csv(HISTORY_PATH, parse_dates=["month"])
    forecast = pd.read_csv(FORECAST_PATH, parse_dates=["month"])
    evaluation = pd.read_csv(EVALUATION_PATH)

    if history.empty or forecast.empty or evaluation.empty:
        raise ValueError("One or more forecasting reports are empty.")

    print("Forecasting reports loaded successfully!")

    return history, forecast, evaluation


def safe_filename(value):
    """Convert category names into safe Windows filenames."""
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")


def save_figure(filename):
    output_path = FIGURE_DIR / filename

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Created: {filename}")


def plot_category_forecasts(history, forecast):
    print("\n2. CREATING CATEGORY FORECAST CHARTS")

    categories = forecast["category"].unique()

    for category in categories:
        historical = history[["month", category]].copy()

        category_forecast = forecast[
            forecast["category"] == category
        ].copy()

        plt.figure(figsize=(12, 6))

        plt.plot(
            historical["month"],
            historical[category],
            label="Historical Demand",
            linewidth=2
        )

        plt.plot(
            category_forecast["month"],
            category_forecast["forecast_units"],
            label="Forecast Demand",
            marker="o",
            linewidth=2,
            linestyle="--"
        )

        plt.axvline(
            historical["month"].max(),
            linestyle=":",
            linewidth=1.5,
            label="Forecast Start"
        )

        plt.title(
            f"Monthly Demand Forecast - {category}",
            fontsize=14,
            fontweight="bold"
        )

        plt.xlabel("Month")
        plt.ylabel("Demand (Units)")
        plt.legend()
        plt.grid(alpha=0.25)
        plt.xticks(rotation=45)

        filename = f"forecast_{safe_filename(category)}.png"
        save_figure(filename)


def plot_combined_forecast(history, forecast):
    print("\n3. CREATING COMBINED DEMAND FORECAST")

    historical = pd.DataFrame({
        "month": history["month"],
        "total_demand": history.drop(columns=["month"]).sum(axis=1)
    })

    forecast_total = (
        forecast.groupby("month")["forecast_units"]
        .sum()
        .reset_index()
    )

    plt.figure(figsize=(13, 6))

    plt.plot(
        historical["month"],
        historical["total_demand"],
        label="Historical Total Demand",
        linewidth=2
    )

    plt.plot(
        forecast_total["month"],
        forecast_total["forecast_units"],
        label="Forecast Total Demand",
        marker="o",
        linewidth=2,
        linestyle="--"
    )

    plt.axvline(
        historical["month"].max(),
        linestyle=":",
        linewidth=1.5,
        label="Forecast Start"
    )

    plt.title(
        "SupplySense - Combined Monthly Demand Forecast",
        fontsize=15,
        fontweight="bold"
    )

    plt.xlabel("Month")
    plt.ylabel("Demand (Units)")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.xticks(rotation=45)

    save_figure("combined_demand_forecast.png")


def plot_model_accuracy(evaluation):
    print("\n4. CREATING MODEL ACCURACY COMPARISON")

    for metric in ["rmse", "wape_percentage"]:
        pivot = evaluation.pivot(
            index="category",
            columns="model",
            values=metric
        )

        ax = pivot.plot(
            kind="bar",
            figsize=(12, 6),
            width=0.75
        )

        metric_label = (
            "RMSE (Units)"
            if metric == "rmse"
            else "WAPE (%)"
        )

        ax.set_title(
            f"Forecast Model Comparison - {metric_label}",
            fontsize=14,
            fontweight="bold"
        )

        ax.set_xlabel("Product Category")
        ax.set_ylabel(metric_label)
        ax.tick_params(axis="x", rotation=25)
        ax.legend(title="Forecasting Model")
        ax.grid(axis="y", alpha=0.25)

        save_figure(f"model_comparison_{metric}.png")


def plot_category_contribution(forecast):
    print("\n5. CREATING CATEGORY CONTRIBUTION CHART")

    category_totals = (
        forecast.groupby("category")["forecast_units"]
        .sum()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(11, 6))

    plt.pie(
        category_totals.values,
        labels=category_totals.index,
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"edgecolor": "white"}
    )

    plt.title(
        "Six-Month Forecast Demand Contribution by Category",
        fontsize=14,
        fontweight="bold"
    )

    plt.axis("equal")

    save_figure("forecast_category_contribution.png")


def main():
    print("=" * 65)
    print("SUPPLYSENSE - DEMAND FORECAST VISUALIZATION")
    print("=" * 65)

    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    history, forecast, evaluation = load_forecasting_reports()

    plot_category_forecasts(history, forecast)
    plot_combined_forecast(history, forecast)
    plot_model_accuracy(evaluation)
    plot_category_contribution(forecast)

    print("\n" + "=" * 65)
    print("FORECAST VISUALIZATION COMPLETED SUCCESSFULLY")
    print("=" * 65)

    print(f"\nCharts saved in: {FIGURE_DIR}")


if __name__ == "__main__":
    main()
