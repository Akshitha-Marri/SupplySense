
from pathlib import Path
import json
import pandas as pd


# ============================================================
# SUPPLYSENSE - FINANCIAL IMPACT ANALYSIS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "supplysense_cleaned.csv"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "financial_impact"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    print("Loading SupplySense dataset...")

    df = pd.read_csv(DATA_FILE)

    print(f"Records loaded: {len(df):,}")

    required_columns = [
        "Market",
        "Category Name",
        "Late_delivery_risk",
        "Sales",
        "Order Profit Per Order",
        "Order Item Quantity",
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    return df


def prepare_data(df):
    print("\nPreparing financial data...")

    numeric_columns = [
        "Sales",
        "Order Profit Per Order",
        "Late_delivery_risk",
        "Order Item Quantity",
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Sales"] = df["Sales"].fillna(0)
    df["Order Profit Per Order"] = (
        df["Order Profit Per Order"].fillna(0)
    )
    df["Late_delivery_risk"] = df["Late_delivery_risk"].fillna(0)

    # Flagged records are treated as delivery-risk records.
    df["Is_Delivery_Risk"] = df["Late_delivery_risk"] == 1

    # Exposure associated with delivery-risk records.
    df["Estimated_Revenue_Exposure"] = (
        df["Sales"].where(df["Is_Delivery_Risk"], 0)
    )

    df["Estimated_Profit_Exposure"] = (
        df["Order Profit Per Order"].where(
            df["Is_Delivery_Risk"], 0
        )
    )

    return df


def calculate_overall_impact(df):
    print("\nCalculating overall financial impact...")

    total_revenue = df["Sales"].sum()
    total_profit = df["Order Profit Per Order"].sum()

    profit_margin = (
        total_profit / total_revenue * 100
        if total_revenue else 0
    )

    risk_records = int(df["Is_Delivery_Risk"].sum())
    risk_rate = (
        risk_records / len(df) * 100
        if len(df) else 0
    )

    revenue_exposure = df["Estimated_Revenue_Exposure"].sum()
    profit_exposure = df["Estimated_Profit_Exposure"].sum()

    summary = {
        "total_records": int(len(df)),
        "delivery_risk_records": risk_records,
        "delivery_risk_percentage": round(risk_rate, 2),
        "total_revenue": round(float(total_revenue), 2),
        "total_profit": round(float(total_profit), 2),
        "overall_profit_margin_percentage": round(
            float(profit_margin), 2
        ),
        "estimated_revenue_exposure": round(
            float(revenue_exposure), 2
        ),
        "estimated_profit_exposure": round(
            float(profit_exposure), 2
        ),
    }

    print("\nOVERALL FINANCIAL IMPACT")
    print("-" * 60)

    for key, value in summary.items():
        print(f"{key}: {value}")

    return summary


def calculate_market_impact(df):
    print("\nCalculating market-wise financial impact...")

    result = (
        df.groupby("Market", dropna=False)
        .agg(
            total_revenue=("Sales", "sum"),
            total_profit=("Order Profit Per Order", "sum"),
            delivery_risk_records=("Is_Delivery_Risk", "sum"),
            estimated_revenue_exposure=(
                "Estimated_Revenue_Exposure", "sum"
            ),
            estimated_profit_exposure=(
                "Estimated_Profit_Exposure", "sum"
            ),
        )
        .reset_index()
    )

    result["profit_margin_percentage"] = (
        result["total_profit"] / result["total_revenue"] * 100
    ).where(result["total_revenue"] != 0, 0)

    result = result.sort_values(
        "estimated_profit_exposure", ascending=False
    )

    result.to_csv(
        OUTPUT_DIR / "market_financial_impact.csv",
        index=False
    )

    print("\nMARKET FINANCIAL IMPACT")
    print(result.to_string(index=False))

    return result


def calculate_category_impact(df):
    print("\nCalculating product-category financial impact...")

    result = (
        df.groupby("Category Name", dropna=False)
        .agg(
            total_revenue=("Sales", "sum"),
            total_profit=("Order Profit Per Order", "sum"),
            delivery_risk_records=("Is_Delivery_Risk", "sum"),
            estimated_revenue_exposure=(
                "Estimated_Revenue_Exposure", "sum"
            ),
            estimated_profit_exposure=(
                "Estimated_Profit_Exposure", "sum"
            ),
        )
        .reset_index()
    )

    result["profit_margin_percentage"] = (
        result["total_profit"] / result["total_revenue"] * 100
    ).where(result["total_revenue"] != 0, 0)

    result = result.sort_values(
        "estimated_profit_exposure", ascending=False
    )

    result.to_csv(
        OUTPUT_DIR / "product_financial_impact.csv",
        index=False
    )

    print("\nPRODUCT CATEGORY FINANCIAL IMPACT")
    print(result.head(10).to_string(index=False))

    return result


def calculate_improvement_scenarios(summary):
    print("\nCalculating illustrative improvement scenarios...")

    exposure = summary["estimated_profit_exposure"]

    scenarios = []

    for improvement in [10, 20, 30, 40, 50]:
        amount = exposure * improvement / 100

        scenarios.append({
            "improvement_percentage": improvement,
            "illustrative_exposure_reduction": round(amount, 2),
        })

    result = pd.DataFrame(scenarios)

    result.to_csv(
        OUTPUT_DIR / "financial_improvement_scenarios.csv",
        index=False
    )

    print("\nILLUSTRATIVE IMPROVEMENT SCENARIOS")
    print(result.to_string(index=False))

    return result


def save_summary(summary):
    output_file = OUTPUT_DIR / "financial_impact_summary.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print(f"\nSummary saved: {output_file}")


def main():
    print("=" * 65)
    print("SUPPLYSENSE - FINANCIAL IMPACT ANALYSIS")
    print("=" * 65)

    df = load_data()
    df = prepare_data(df)

    summary = calculate_overall_impact(df)

    calculate_market_impact(df)
    calculate_category_impact(df)
    calculate_improvement_scenarios(summary)

    save_summary(summary)

    print("\n" + "=" * 65)
    print("FINANCIAL IMPACT ANALYSIS COMPLETED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    main()
