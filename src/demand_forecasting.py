
"""
SUPPLYSENSE - DEMAND FORECASTING

Forecasts monthly product-category demand using:
1. Seasonal Naive
2. Additive Holt-Winters

Historical cutoff: September 2017
Validation period: April 2017 - September 2017
Forecast horizon: October 2017 - March 2018

Note: The source dataset changes category composition significantly
after September 2017. Later months are excluded from this exercise.
"""

import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "supplysense_cleaned.csv"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "forecasting"

DATE_COLUMN = "order date (DateOrders)"
CATEGORY_COLUMN = "Category Name"
QUANTITY_COLUMN = "Order Item Quantity"

HISTORICAL_CUTOFF = "2017-09-01"
VALIDATION_MONTHS = 6
FORECAST_MONTHS = 6
TOP_CATEGORIES = 5
SEASONAL_PERIODS = 12


def load_dataset():
    """Load and validate the cleaned dataset."""

    print("\n1. LOADING CLEANED DATASET")

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(
        DATA_PATH,
        parse_dates=[DATE_COLUMN]
    )

    required_columns = [
        DATE_COLUMN,
        CATEGORY_COLUMN,
        QUANTITY_COLUMN
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns missing: {missing_columns}"
        )

    df = df.dropna(
        subset=[DATE_COLUMN, CATEGORY_COLUMN, QUANTITY_COLUMN]
    ).copy()

    df[QUANTITY_COLUMN] = pd.to_numeric(
        df[QUANTITY_COLUMN],
        errors="coerce"
    )

    df = df.dropna(subset=[QUANTITY_COLUMN])

    df["month"] = (
        df[DATE_COLUMN]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    cutoff = pd.Timestamp(HISTORICAL_CUTOFF)

    df = df[df["month"] <= cutoff].copy()

    if df.empty:
        raise ValueError(
            "No historical records found before the cutoff."
        )

    print(f"Dataset records: {len(df):,}")
    print(f"Historical cutoff: {HISTORICAL_CUTOFF}")

    return df


def prepare_monthly_demand(df):
    """Create a complete monthly demand history for top categories."""

    print("\n2. PREPARING MONTHLY CATEGORY DEMAND")

    category_totals = (
        df.groupby(CATEGORY_COLUMN)[QUANTITY_COLUMN]
        .sum()
        .sort_values(ascending=False)
    )

    selected_categories = category_totals.head(
        TOP_CATEGORIES
    ).index.tolist()

    print("\nSelected product categories:")

    for category in selected_categories:
        print(
            f"{category}: "
            f"{category_totals[category]:,.0f} units"
        )

    monthly = (
        df[df[CATEGORY_COLUMN].isin(selected_categories)]
        .groupby(["month", CATEGORY_COLUMN])[QUANTITY_COLUMN]
        .sum()
        .unstack(fill_value=0)
    )

    date_range = pd.date_range(
        start=df["month"].min(),
        end=pd.Timestamp(HISTORICAL_CUTOFF),
        freq="MS"
    )

    monthly = monthly.reindex(
        index=date_range,
        columns=selected_categories,
        fill_value=0
    )

    monthly.index.name = "month"

    print(
        f"\nHistorical observations: {len(monthly)} months"
    )
    print(
        f"Historical period: "
        f"{monthly.index.min().date()} to "
        f"{monthly.index.max().date()}"
    )

    if len(monthly) < 24:
        raise ValueError(
            "At least 24 monthly observations are required "
            "for this seasonal forecasting exercise."
        )

    return monthly


def calculate_metrics(actual, predicted):
    """Calculate RMSE and WAPE."""

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    rmse = float(
        np.sqrt(mean_squared_error(actual, predicted))
    )

    total_actual = float(np.sum(np.abs(actual)))

    if total_actual == 0:
        wape = None
    else:
        wape = float(
            np.sum(np.abs(actual - predicted))
            / total_actual
            * 100
        )

    return {
        "rmse": rmse,
        "wape_percentage": wape
    }


def fit_holt_winters(training_data):
    """Fit an additive Holt-Winters seasonal model."""

    model = ExponentialSmoothing(
        training_data.astype(float),
        trend="add",
        damped_trend=True,
        seasonal="add",
        seasonal_periods=SEASONAL_PERIODS,
        initialization_method="estimated"
    )

    return model.fit(optimized=True)


def evaluate_category(category, series):
    """Evaluate both forecasting models using a time-based holdout."""

    validation_start = len(series) - VALIDATION_MONTHS
    validation_end = len(series)

    if validation_start < SEASONAL_PERIODS * 2:
        raise ValueError(
            f"Insufficient training history for {category}."
        )

    training = series.iloc[:validation_start]
    actual = series.iloc[validation_start:validation_end]

    # Seasonal Naive: use the same months from the previous year.
    seasonal_predictions = series.iloc[
        validation_start - SEASONAL_PERIODS:
        validation_end - SEASONAL_PERIODS
    ].to_numpy(dtype=float)

    seasonal_predictions = np.maximum(
        seasonal_predictions,
        0
    )

    seasonal_metrics = calculate_metrics(
        actual,
        seasonal_predictions
    )

    evaluation_rows = [
        {
            "category": category,
            "model": "Seasonal Naive",
            **seasonal_metrics
        }
    ]

    # Holt-Winters validation.
    try:
        hw_model = fit_holt_winters(training)

        hw_predictions = np.asarray(
            hw_model.forecast(VALIDATION_MONTHS),
            dtype=float
        )

        hw_predictions = np.maximum(hw_predictions, 0)

        hw_metrics = calculate_metrics(
            actual,
            hw_predictions
        )

        evaluation_rows.append({
            "category": category,
            "model": "Holt-Winters",
            **hw_metrics
        })

    except Exception as error:
        print(
            f"Warning: Holt-Winters validation failed "
            f"for {category}: {error}"
        )

        hw_metrics = {
            "rmse": float("inf"),
            "wape_percentage": None
        }

        evaluation_rows.append({
            "category": category,
            "model": "Holt-Winters",
            **hw_metrics
        })

    valid_models = [
        row for row in evaluation_rows
        if np.isfinite(row["rmse"])
    ]

    selected = min(
        valid_models,
        key=lambda row: row["rmse"]
    )

    print(f"\n{category}")
    print(
        f"  Seasonal Naive RMSE: "
        f"{seasonal_metrics['rmse']:.2f}"
    )
    print(
        f"  Seasonal Naive WAPE: "
        f"{seasonal_metrics['wape_percentage']:.2f}%"
    )

    if np.isfinite(hw_metrics["rmse"]):
        print(
            f"  Holt-Winters RMSE: "
            f"{hw_metrics['rmse']:.2f}"
        )
        print(
            f"  Holt-Winters WAPE: "
            f"{hw_metrics['wape_percentage']:.2f}%"
        )
    else:
        print("  Holt-Winters: unavailable")

    print(f"  Selected model: {selected['model']}")

    return selected["model"], evaluation_rows


def generate_category_forecast(category, series, selected_model):
    """Refit the selected model on all available history."""

    if selected_model == "Holt-Winters":
        fitted_model = fit_holt_winters(series)

        predictions = np.asarray(
            fitted_model.forecast(FORECAST_MONTHS),
            dtype=float
        )

    else:
        # For Oct-Mar, use Oct-Mar demand from the previous year.
        predictions = series.iloc[
            -SEASONAL_PERIODS:
            -SEASONAL_PERIODS + FORECAST_MONTHS
        ].to_numpy(dtype=float)

    predictions = np.maximum(predictions, 0)

    future_dates = pd.date_range(
        start=series.index[-1] + pd.offsets.MonthBegin(1),
        periods=FORECAST_MONTHS,
        freq="MS"
    )

    forecast_df = pd.DataFrame({
        "month": future_dates,
        "category": category,
        "forecast_units": np.round(predictions, 2),
        "selected_model": selected_model
    })

    return forecast_df


def save_outputs(monthly_history, evaluation_rows, forecast_frames):
    """Save forecasting results and a summary report."""

    print("\n4. SAVING FORECASTING REPORTS")

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    history_path = OUTPUT_DIR / "monthly_demand_history.csv"
    evaluation_path = OUTPUT_DIR / "forecast_model_evaluation.csv"
    forecast_path = OUTPUT_DIR / "demand_forecast.csv"
    summary_path = OUTPUT_DIR / "forecasting_summary.json"

    monthly_history.to_csv(history_path)

    evaluation_df = pd.DataFrame(evaluation_rows)

    evaluation_df.to_csv(
        evaluation_path,
        index=False
    )

    forecast_df = pd.concat(
        forecast_frames,
        ignore_index=True
    )

    forecast_df.to_csv(
        forecast_path,
        index=False
    )

    summary = {
        "project": "SupplySense",
        "analysis": "Monthly Product Category Demand Forecasting",
        "historical_start": str(
            monthly_history.index.min().date()
        ),
        "historical_end": str(
            monthly_history.index.max().date()
        ),
        "historical_observations": int(len(monthly_history)),
        "validation_period_months": VALIDATION_MONTHS,
        "forecast_horizon_months": FORECAST_MONTHS,
        "forecast_start": str(
            forecast_df["month"].min().date()
        ),
        "forecast_end": str(
            forecast_df["month"].max().date()
        ),
        "historical_cutoff_reason": (
            "The dataset shows a major category-composition "
            "change after September 2017. Later months were "
            "excluded from this category forecasting exercise."
        ),
        "model_selection_metric": "Lowest validation RMSE",
        "secondary_metric": "WAPE",
        "categories": {}
    }

    for category in monthly_history.columns:
        category_evaluation = evaluation_df[
            evaluation_df["category"] == category
        ]

        selected_row = category_evaluation.loc[
            category_evaluation["rmse"].idxmin()
        ]

        category_forecast = forecast_df[
            forecast_df["category"] == category
        ]

        summary["categories"][category] = {
            "historical_total_units": float(
                monthly_history[category].sum()
            ),
            "selected_model": str(selected_row["model"]),
            "validation_rmse": float(selected_row["rmse"]),
            "validation_wape_percentage": (
                None
                if pd.isna(selected_row["wape_percentage"])
                else float(selected_row["wape_percentage"])
            ),
            "forecast_total_units": float(
                category_forecast["forecast_units"].sum()
            )
        }

    with open(
        summary_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            summary,
            file,
            indent=4,
            allow_nan=False
        )

    print(f"Saved: {history_path}")
    print(f"Saved: {evaluation_path}")
    print(f"Saved: {forecast_path}")
    print(f"Saved: {summary_path}")

    return forecast_df, evaluation_df


def main():
    print("=" * 65)
    print("SUPPLYSENSE - DEMAND FORECASTING")
    print("=" * 65)

    df = load_dataset()

    monthly_history = prepare_monthly_demand(df)

    print("\n3. MODEL EVALUATION AND FORECASTING")

    evaluation_rows = []
    forecast_frames = []

    for category in monthly_history.columns:
        series = monthly_history[category].astype(float)

        selected_model, category_rows = evaluate_category(
            category,
            series
        )

        evaluation_rows.extend(category_rows)

        category_forecast = generate_category_forecast(
            category,
            series,
            selected_model
        )

        forecast_frames.append(category_forecast)

    forecast_df, evaluation_df = save_outputs(
        monthly_history,
        evaluation_rows,
        forecast_frames
    )

    print("\n5. FORECAST RESULTS")

    print(
        forecast_df.pivot(
            index="month",
            columns="category",
            values="forecast_units"
        ).round(0).to_string()
    )

    print("\nMODEL EVALUATION SUMMARY")

    print(
        evaluation_df[
            ["category", "model", "rmse", "wape_percentage"]
        ].round(2).to_string(index=False)
    )

    print("\n" + "=" * 65)
    print("DEMAND FORECASTING COMPLETED")
    print("=" * 65)

    print(
        "\nImportant: These are historical demonstration "
        "forecasts for October 2017 to March 2018."
    )


if __name__ == "__main__":
    main()
