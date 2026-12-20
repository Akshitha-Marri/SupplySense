
from pathlib import Path
import json
import pandas as pd


# ============================================================
# SUPPLYSENSE - EXECUTIVE DECISION INTELLIGENCE ENGINE
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"

FINANCIAL_DIR = REPORTS_DIR / "financial_impact"
RISK_DIR = REPORTS_DIR / "risk" / "recommendations"
FORECAST_DIR = REPORTS_DIR / "forecasting"

OUTPUT_DIR = REPORTS_DIR / "executive_decisions"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_existing_reports():
    print("\nLoading existing analytical reports...")

    files = {
        "market": FINANCIAL_DIR / "market_financial_impact.csv",
        "category": FINANCIAL_DIR / "product_financial_impact.csv",
        "risk": RISK_DIR / "risk_recommendations.csv",
        "forecast": FORECAST_DIR / "demand_forecast.csv",
    }

    for name, path in files.items():
        if not path.exists():
            raise FileNotFoundError(
                f"Required {name} report not found: {path}"
            )

    reports = {
        name: pd.read_csv(path)
        for name, path in files.items()
    }

    print("Financial reports loaded.")
    print("Risk recommendations loaded.")
    print("Demand forecasting reports loaded.")

    return reports


def assign_priority(df, column):
    """Assign relative priorities based on descending exposure."""

    df = df.copy()

    values = pd.to_numeric(
        df[column], errors="coerce"
    ).fillna(0)

    percentile = values.rank(
        ascending=False,
        pct=True,
        method="min",
    )

    df["management_priority_score"] = (
        (1 - percentile) * 100
    )

    df["management_priority"] = [
        "High" if score >= 75
        else "Medium" if score >= 40
        else "Low"
        for score in df["management_priority_score"]
    ]

    return df


def analyze_market_priorities(market_df):
    print("\nAnalyzing market priorities...")

    df = assign_priority(
        market_df,
        "estimated_profit_exposure",
    )

    df = df.sort_values(
        "estimated_profit_exposure",
        ascending=False,
    )

    df.to_csv(
        OUTPUT_DIR / "executive_market_priorities.csv",
        index=False,
    )

    print("\nMARKET PRIORITIES")

    print(
        df[
            [
                "Market",
                "estimated_profit_exposure",
                "management_priority_score",
                "management_priority",
            ]
        ].to_string(index=False)
    )

    return df


def analyze_category_priorities(category_df):
    print("\nAnalyzing product category priorities...")

    df = assign_priority(
        category_df,
        "estimated_profit_exposure",
    )

    df = df.sort_values(
        "estimated_profit_exposure",
        ascending=False,
    )

    df.to_csv(
        OUTPUT_DIR / "executive_category_priorities.csv",
        index=False,
    )

    print("\nTOP PRODUCT CATEGORY PRIORITIES")

    print(
        df[
            [
                "Category Name",
                "estimated_profit_exposure",
                "management_priority_score",
                "management_priority",
            ]
        ].head(10).to_string(index=False)
    )

    return df


def analyze_risk_priorities(risk_df):
    print("\nAnalyzing supply chain risk priorities...")

    df = risk_df.copy()

    required_columns = [
        "risk_score",
        "risk_level",
        "category",
        "entity",
        "late_delivery_rate_pct",
        "recommendation",
        "late_associated_profit",
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in risk report: {missing}"
        )

    df["risk_score"] = pd.to_numeric(
        df["risk_score"], errors="coerce"
    ).fillna(0)

    df["late_associated_profit"] = pd.to_numeric(
        df["late_associated_profit"], errors="coerce"
    ).fillna(0)

    df = df.sort_values(
        ["risk_score", "late_associated_profit"],
        ascending=[False, False],
    )

    df.to_csv(
        OUTPUT_DIR / "executive_risk_priorities.csv",
        index=False,
    )

    risk_counts = (
        df["risk_level"]
        .astype(str)
        .str.title()
        .value_counts()
        .to_dict()
    )

    print("\nRISK CLASSIFICATION")

    for level in ["High", "Medium", "Low"]:
        print(f"{level}: {risk_counts.get(level, 0)}")

    print("\nTOP 10 RISK PRIORITIES")

    print(
        df[
            [
                "category",
                "entity",
                "risk_score",
                "risk_level",
                "late_delivery_rate_pct",
                "recommendation",
            ]
        ].head(10).to_string(index=False)
    )

    return df, risk_counts


def analyze_demand_forecasts(forecast_df):
    print("\nAnalyzing demand forecasts...")

    required_columns = [
        "month",
        "category",
        "forecast_units",
        "selected_model",
    ]

    missing = [
        col for col in required_columns
        if col not in forecast_df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in demand forecast: {missing}"
        )

    df = forecast_df.copy()

    df["forecast_units"] = pd.to_numeric(
        df["forecast_units"], errors="coerce"
    ).fillna(0)

    df["month"] = pd.to_datetime(
        df["month"], errors="coerce"
    )

    category_forecast = (
        df.groupby("category", as_index=False)
        .agg(
            total_forecast_demand=("forecast_units", "sum"),
            average_monthly_demand=("forecast_units", "mean"),
            forecast_periods=("month", "nunique"),
            forecasting_model=("selected_model", "first"),
        )
        .sort_values(
            "total_forecast_demand",
            ascending=False,
        )
    )

    category_forecast.to_csv(
        OUTPUT_DIR / "executive_demand_priorities.csv",
        index=False,
    )

    print("\nTOP FORECASTED PRODUCT CATEGORIES")

    print(category_forecast.head(10).to_string(index=False))

    return category_forecast


def generate_management_actions(
    market_df,
    category_df,
    risk_df,
    demand_df,
):
    print("\nGenerating executive management actions...")

    actions = []

    # Market recommendation
    if not market_df.empty:
        market = market_df.iloc[0]

        actions.append({
            "priority": "High",
            "decision_area": "Market Financial Exposure",
            "finding": (
                f"{market['Market']} has the highest "
                "estimated profit exposure."
            ),
            "recommended_action": (
                "Investigate delivery performance, shipping "
                "operations, and order delays in this market."
            ),
            "business_reason": (
                f"Estimated profit exposure: "
                f"${market['estimated_profit_exposure']:,.2f}"
            ),
        })

    # Category recommendation
    if not category_df.empty:
        category = category_df.iloc[0]

        actions.append({
            "priority": "High",
            "decision_area": "Product Category Exposure",
            "finding": (
                f"{category['Category Name']} has the highest "
                "estimated profit exposure."
            ),
            "recommended_action": (
                "Investigate delivery issues and operational "
                "bottlenecks affecting this category."
            ),
            "business_reason": (
                f"Estimated profit exposure: "
                f"${category['estimated_profit_exposure']:,.2f}"
            ),
        })

    # High-risk recommendation
    high_risk = risk_df[
        risk_df["risk_level"]
        .astype(str)
        .str.lower() == "high"
    ]

    if not high_risk.empty:
        top_risk = high_risk.iloc[0]

        actions.append({
            "priority": "Critical",
            "decision_area": "Supply Chain Risk",
            "finding": (
                f"{top_risk['entity']} in "
                f"{top_risk['category']} has the highest "
                "risk score among high-risk entities."
            ),
            "recommended_action": str(
                top_risk["recommendation"]
            ),
            "business_reason": (
                f"Risk score: {top_risk['risk_score']:.2f}; "
                f"late delivery rate: "
                f"{top_risk['late_delivery_rate_pct']:.2f}%"
            ),
        })

    # Demand recommendation
    if not demand_df.empty:
        demand = demand_df.iloc[0]

        actions.append({
            "priority": "Medium",
            "decision_area": "Demand Planning",
            "finding": (
                f"{demand['category']} has the highest "
                "forecasted demand."
            ),
            "recommended_action": (
                "Review inventory availability, replenishment "
                "planning, and warehouse capacity for this category."
            ),
            "business_reason": (
                f"Forecasted demand across available forecast "
                f"periods: "
                f"{demand['total_forecast_demand']:,.2f} units."
            ),
        })

    result = pd.DataFrame(actions)

    result.to_csv(
        OUTPUT_DIR / "executive_management_actions.csv",
        index=False,
    )

    print("\nEXECUTIVE MANAGEMENT ACTIONS")
    print(result.to_string(index=False))

    return result


def create_executive_summary(
    market_df,
    category_df,
    risk_df,
    risk_counts,
    demand_df,
    actions,
):
    print("\nCreating executive summary...")

    summary = {
        "project": "SupplySense",
        "module": "Executive Decision Intelligence Engine",
        "markets_analyzed": int(len(market_df)),
        "product_categories_analyzed": int(len(category_df)),
        "risk_entities_analyzed": int(len(risk_df)),
        "risk_classification": {
            "High": int(risk_counts.get("High", 0)),
            "Medium": int(risk_counts.get("Medium", 0)),
            "Low": int(risk_counts.get("Low", 0)),
        },
        "highest_exposure_market": (
            str(market_df.iloc[0]["Market"])
            if not market_df.empty else None
        ),
        "highest_exposure_category": (
            str(category_df.iloc[0]["Category Name"])
            if not category_df.empty else None
        ),
        "highest_forecast_demand_category": (
            str(demand_df.iloc[0]["category"])
            if not demand_df.empty else None
        ),
        "management_actions_generated": int(len(actions)),
        "top_risk_entities": (
            risk_df.head(5)[
                [
                    "category",
                    "entity",
                    "risk_score",
                    "risk_level",
                ]
            ].to_dict(orient="records")
        ),
        "executive_actions": actions.to_dict(orient="records"),
        "interpretation_note": (
            "Financial exposure represents estimated profit "
            "associated with delivery-risk records, not confirmed "
            "financial losses. Management actions are analytical "
            "recommendations requiring operational validation. "
            "Priority scores are relative rankings within the "
            "available report, not industry-standard risk thresholds."
        ),
    }

    output_file = (
        OUTPUT_DIR / "executive_decision_summary.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4, default=str)

    print(f"Executive summary saved: {output_file}")

    return summary


def main():
    print("=" * 65)
    print("SUPPLYSENSE - EXECUTIVE DECISION INTELLIGENCE ENGINE")
    print("=" * 65)

    reports = load_existing_reports()

    market_priorities = analyze_market_priorities(
        reports["market"]
    )

    category_priorities = analyze_category_priorities(
        reports["category"]
    )

    risk_priorities, risk_counts = analyze_risk_priorities(
        reports["risk"]
    )

    demand_priorities = analyze_demand_forecasts(
        reports["forecast"]
    )

    actions = generate_management_actions(
        market_priorities,
        category_priorities,
        risk_priorities,
        demand_priorities,
    )

    create_executive_summary(
        market_priorities,
        category_priorities,
        risk_priorities,
        risk_counts,
        demand_priorities,
        actions,
    )

    print("\n" + "=" * 65)
    print("EXECUTIVE DECISION ENGINE COMPLETED SUCCESSFULLY!")
    print(f"Reports saved in: {OUTPUT_DIR}")
    print("=" * 65)


if __name__ == "__main__":
    main()
