
from pathlib import Path
import json

import pandas as pd


# =====================================================
# SUPPLYSENSE - DATA CLEANING AND VALIDATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "DataCoSupplyChainDataset.csv"
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

CLEANED_DATASET_PATH = (
    PROCESSED_DIR / "supplysense_cleaned.csv"
)

CLEANING_REPORT_PATH = (
    REPORTS_DIR / "data_cleaning_report.json"
)


# Explicit allowlist: only columns required for analytics.
# Customer personal information is deliberately excluded.

ANALYTICS_COLUMNS = [
    "Type",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Benefit per order",
    "Sales per customer",
    "Delivery Status",
    "Late_delivery_risk",
    "Category Id",
    "Category Name",
    "Department Id",
    "Department Name",
    "Market",
    "Order City",
    "Order Country",
    "order date (DateOrders)",
    "Order Id",
    "Order Item Cardprod Id",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Profit Ratio",
    "Order Item Quantity",
    "Sales",
    "Order Item Total",
    "Order Profit Per Order",
    "Order Region",
    "Order State",
    "Order Status",
    "Product Card Id",
    "Product Category Id",
    "Product Name",
    "Product Price",
    "Product Status",
    "shipping date (DateOrders)",
    "Shipping Mode",
]

REQUIRED_COLUMNS = [
    "Order Id",
    "Order Item Id",
    "order date (DateOrders)",
    "Sales",
    "Order Item Quantity",
]


NUMERIC_COLUMNS = [
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Benefit per order",
    "Sales per customer",
    "Late_delivery_risk",
    "Category Id",
    "Department Id",
    "Order Item Cardprod Id",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Profit Ratio",
    "Order Item Quantity",
    "Sales",
    "Order Item Total",
    "Order Profit Per Order",
    "Order Id",
    "Product Card Id",
    "Product Category Id",
    "Product Price",
    "Product Status",
]


DATE_COLUMNS = [
    "order date (DateOrders)",
    "shipping date (DateOrders)",
]


def load_dataset():
    """Load the original raw dataset."""

    if not RAW_DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {RAW_DATASET_PATH}"
        )

    return pd.read_csv(
        RAW_DATASET_PATH,
        encoding="latin1"
    )


def select_analytics_columns(df):
    """Select only approved analytics columns."""

    missing_required = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_required:
        raise ValueError(
            f"Required columns are missing: {missing_required}"
        )

    available_columns = [
        column
        for column in ANALYTICS_COLUMNS
        if column in df.columns
    ]

    return df[available_columns].copy()


def clean_text_columns(df):
    """Remove surrounding whitespace and normalize blanks."""

    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    return df


def convert_data_types(df):
    """Convert numeric and date columns safely."""

    for column in NUMERIC_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    for column in DATE_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                format="mixed",
                errors="coerce"
            )

    return df


def remove_invalid_records(df):
    """Remove rows missing essential analytics fields."""

    rows_before = len(df)

    df = df.dropna(
        subset=REQUIRED_COLUMNS
    ).copy()

    rows_removed = rows_before - len(df)

    return df, rows_removed


def remove_duplicate_records(df):
    """Remove exact duplicate records."""

    duplicates = int(df.duplicated().sum())

    df = df.drop_duplicates().copy()

    return df, duplicates


def create_analytics_features(df):
    """Create useful supply-chain analytics features."""

    order_date = "order date (DateOrders)"

    if order_date in df.columns:
        df["order_year"] = df[order_date].dt.year
        df["order_month"] = df[order_date].dt.month
        df["order_quarter"] = (
            df[order_date].dt.quarter
        )

    actual_days = "Days for shipping (real)"
    scheduled_days = "Days for shipment (scheduled)"

    if actual_days in df.columns and scheduled_days in df.columns:
        df["delivery_delay_days"] = (
            df[actual_days] - df[scheduled_days]
        )

        df["is_late_delivery"] = (
            df["delivery_delay_days"] > 0
        )

    return df


def generate_cleaning_report(
    original_df,
    cleaned_df,
    removed_invalid,
    removed_duplicates
):
    """Generate a summary of the cleaning process."""

    report = {
        "project": "SupplySense",
        "dataset": RAW_DATASET_PATH.name,
        "original_rows": int(len(original_df)),
        "cleaned_rows": int(len(cleaned_df)),
        "original_columns": int(original_df.shape[1]),
        "cleaned_columns": int(cleaned_df.shape[1]),
        "rows_removed_missing_critical_values": int(
            removed_invalid
        ),
        "duplicate_rows_removed": int(
            removed_duplicates
        ),
        "columns_excluded": [
            column
            for column in original_df.columns
            if column not in ANALYTICS_COLUMNS
        ],
        "missing_values_after_cleaning": {
            column: int(count)
            for column, count in
            cleaned_df.isnull().sum().items()
            if count > 0
        },
        "duplicate_rows_after_cleaning": int(
            cleaned_df.duplicated().sum()
        ),
        "privacy_check": {
            "customer_password_included": (
                "Customer Password" in cleaned_df.columns
            ),
            "customer_email_included": (
                "Customer Email" in cleaned_df.columns
            ),
            "customer_names_included": any(
                column in cleaned_df.columns
                for column in [
                    "Customer Fname",
                    "Customer Lname"
                ]
            ),
        },
    }

    return report


def save_outputs(cleaned_df, report):
    """Save the processed dataset and cleaning report."""

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    cleaned_df.to_csv(
        CLEANED_DATASET_PATH,
        index=False,
        encoding="utf-8"
    )

    with open(
        CLEANING_REPORT_PATH,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            report,
            file,
            indent=4
        )

    print("\nOUTPUT FILES GENERATED")
    print("-" * 55)
    print(f"Cleaned dataset: {CLEANED_DATASET_PATH}")
    print(f"Cleaning report: {CLEANING_REPORT_PATH}")


def main():
    print("=" * 60)
    print("SUPPLYSENSE - DATA CLEANING AND VALIDATION")
    print("=" * 60)

    print("\nLoading original dataset...")

    original_df = load_dataset()

    print("Dataset loaded successfully!")
    print(f"Original rows: {len(original_df):,}")
    print(f"Original columns: {len(original_df.columns)}")

    print("\nSelecting analytics columns...")

    cleaned_df = select_analytics_columns(
        original_df
    )

    print(
        f"Selected columns: {len(cleaned_df.columns)}"
    )

    print("\nCleaning text values...")

    cleaned_df = clean_text_columns(
        cleaned_df
    )

    print("Text cleaning completed.")

    print("\nConverting data types...")

    cleaned_df = convert_data_types(
        cleaned_df
    )

    print("Data type conversion completed.")

    print("\nRemoving invalid records...")

    cleaned_df, removed_invalid = (
        remove_invalid_records(cleaned_df)
    )

    print(
        f"Rows removed: {removed_invalid:,}"
    )

    print("\nRemoving duplicate records...")

    cleaned_df, removed_duplicates = (
        remove_duplicate_records(cleaned_df)
    )

    print(
        f"Duplicates removed: {removed_duplicates:,}"
    )

    print("\nCreating analytics features...")

    cleaned_df = create_analytics_features(
        cleaned_df
    )

    print("Analytics features created.")

    report = generate_cleaning_report(
        original_df,
        cleaned_df,
        removed_invalid,
        removed_duplicates
    )

    save_outputs(
        cleaned_df,
        report
    )

    print("\nCLEANING SUMMARY")
    print("-" * 55)
    print(
        f"Original rows: {report['original_rows']:,}"
    )
    print(
        f"Cleaned rows: {report['cleaned_rows']:,}"
    )
    print(
        f"Original columns: {report['original_columns']}"
    )
    print(
        f"Cleaned columns: {report['cleaned_columns']}"
    )
    print(
        f"Remaining duplicates: "
        f"{report['duplicate_rows_after_cleaning']}"
    )

    print("\nPRIVACY VALIDATION")
    print("-" * 55)

    for key, value in report["privacy_check"].items():
        print(f"{key}: {value}")

    print("\nSUPPLYSENSE DATA CLEANING COMPLETED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
