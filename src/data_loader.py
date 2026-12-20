
from pathlib import Path

import pandas as pd


# =====================================================
# SUPPLYSENSE - REUSABLE DATA LOADER
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "supplysense_cleaned.csv"
)

DATE_COLUMNS = [
    "order date (DateOrders)",
    "shipping date (DateOrders)",
]

REQUIRED_COLUMNS = [
    "Order Id",
    "Order Item Id",
    "Sales",
    "Order Item Quantity",
    "Order Country",
    "Category Name",
    "Shipping Mode",
    "order_year",
    "order_month",
    "order_quarter",
]


def load_data():
    """Load and validate the cleaned SupplySense dataset."""

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found: {DATASET_PATH}"
        )

    print("Loading SupplySense dataset...")

    df = pd.read_csv(
        DATASET_PATH,
        parse_dates=DATE_COLUMNS
    )

    print("Dataset loaded successfully!")

    return df


def validate_data(df):
    """Validate required columns and dataset quality."""

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns missing: {missing_columns}"
        )

    if df.empty:
        raise ValueError(
            "The SupplySense dataset is empty."
        )

    if df[DATE_COLUMNS].isnull().any().any():
        raise ValueError(
            "Invalid or missing dates detected."
        )

    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:
        raise ValueError(
            f"Dataset contains {duplicate_count} duplicate rows."
        )

    print("Dataset validation passed!")

    return True


def get_data_summary(df):
    """Generate a concise dataset summary."""

    return {
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_values": int(df.isnull().sum().sum()),
        "start_date": str(
            df[DATE_COLUMNS[0]].min()
        ),
        "end_date": str(
            df[DATE_COLUMNS[0]].max()
        ),
        "total_orders": int(
            df["Order Id"].nunique()
        ),
        "total_order_items": int(
            df["Order Item Id"].nunique()
        ),
    }


def main():
    print("=" * 60)
    print("SUPPLYSENSE - DATA LOADER")
    print("=" * 60)

    df = load_data()

    validate_data(df)

    summary = get_data_summary(df)

    print("\nDATASET SUMMARY")
    print("-" * 60)

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nDATA LOADER COMPLETED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    main()
