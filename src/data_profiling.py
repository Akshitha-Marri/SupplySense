
from pathlib import Path
import json

import pandas as pd


# ==========================================
# SUPPLYSENSE - DATA PROFILING MODULE
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "DataCoSupplyChainDataset.csv"
)

REPORTS_DIR = PROJECT_ROOT / "reports"


def load_dataset():
    """Load the original DataCo supply chain dataset."""

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    return pd.read_csv(
        DATASET_PATH,
        encoding="latin1"
    )


def generate_data_profile(df):
    """Generate a comprehensive dataset profile."""

    missing_counts = df.isnull().sum()

    profile = {
        "dataset_name": DATASET_PATH.name,
        "total_rows": int(df.shape[0]),
        "total_columns": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_mb": round(
            df.memory_usage(deep=True).sum() / (1024 ** 2),
            2
        ),
        "columns": []
    }

    for column in df.columns:
        missing = int(missing_counts[column])

        column_profile = {
            "column_name": column,
            "data_type": str(df[column].dtype),
            "missing_values": missing,
            "missing_percentage": round(
                (missing / len(df)) * 100, 2
            ),
            "unique_values": int(df[column].nunique()),
        }

        profile["columns"].append(column_profile)

    return profile


def save_reports(profile):
    """Save profiling results in JSON and CSV formats."""

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    json_path = REPORTS_DIR / "data_profile.json"
    csv_path = REPORTS_DIR / "data_quality_report.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(profile, file, indent=4)

    columns_df = pd.DataFrame(profile["columns"])

    columns_df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8"
    )

    print("\nREPORTS GENERATED SUCCESSFULLY")
    print(f"JSON report: {json_path}")
    print(f"CSV report: {csv_path}")


def main():
    print("=" * 55)
    print("SUPPLYSENSE - DATA PROFILING")
    print("=" * 55)

    print("\nLoading dataset...")

    df = load_dataset()

    print("Dataset loaded successfully!")
    print(f"Total rows: {df.shape[0]:,}")
    print(f"Total columns: {df.shape[1]}")

    print("\nGenerating data profile...")

    profile = generate_data_profile(df)

    print("\nDATASET SUMMARY")
    print("-" * 55)
    print(f"Duplicate rows: {profile['duplicate_rows']:,}")
    print(f"Memory usage: {profile['memory_usage_mb']} MB")

    print("\nCOLUMNS WITH MISSING VALUES")
    print("-" * 55)

    for column in profile["columns"]:
        if column["missing_values"] > 0:
            print(
                f"{column['column_name']}: "
                f"{column['missing_values']:,} "
                f"({column['missing_percentage']}%)"
            )

    save_reports(profile)

    print("\nDATA PROFILING COMPLETED SUCCESSFULLY!")
    print("=" * 55)


if __name__ == "__main__":
    main()
