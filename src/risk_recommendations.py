
import json
from pathlib import Path

import pandas as pd


# ============================================================
# SUPPLYSENSE - RISK RECOMMENDATIONS ENGINE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
RISK_DIR = BASE_DIR / "reports" / "risk"
OUTPUT_DIR = RISK_DIR / "recommendations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REPORTS = {
    "Shipping Mode": "shipping_mode_risk.csv",
    "Market": "market_delivery_risk.csv",
    "Region": "regional_delivery_risk.csv",
    "Country": "country_delivery_risk.csv",
    "Product": "product_delivery_risk.csv",
}


def load_report(category, filename):
    path = RISK_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing report: {path}")

    df = pd.read_csv(path)

    print(f"Loaded {category}: {len(df)} records")

    return df


def classify_risk(score):
    if score >= 70:
        return "High"
    elif score >= 40:
        return "Medium"
    return "Low"


def generate_recommendation(category, entity, rate):
    if category == "Shipping Mode":
        return (
            f"Review {entity} shipping operations, "
            "delivery commitments and carrier performance."
        )

    if category == "Market":
        return (
            f"Investigate logistics bottlenecks in {entity} "
            "and review regional delivery planning."
        )

    if category == "Region":
        return (
            f"Review transportation routes, distribution "
            f"capacity and fulfillment operations in {entity}."
        )

    if category == "Country":
        return (
            f"Investigate country-level delivery delays in {entity} "
            "and evaluate local logistics performance."
        )

    if category == "Product":
        return (
            f"Review inventory availability, fulfillment "
            f"and shipping processes for {entity}."
        )

    return "Investigate delivery performance."


def calculate_risk(category, df):
    entity_columns = {
        "Shipping Mode": "Shipping Mode",
        "Market": "Market",
        "Region": "Order Region",
        "Country": "Order Country",
        "Product": "Product Name",
    }

    entity_col = entity_columns[category]

    required_columns = [
        entity_col,
        "total_items",
        "late_items",
        "late_delivery_rate_pct",
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing column '{column}' in {category} report"
            )

    df = df.copy()

    df["total_items"] = pd.to_numeric(
        df["total_items"], errors="coerce"
    ).fillna(0)

    df["late_items"] = pd.to_numeric(
        df["late_items"], errors="coerce"
    ).fillna(0)

    df["late_delivery_rate_pct"] = pd.to_numeric(
        df["late_delivery_rate_pct"], errors="coerce"
    ).fillna(0)

    if "late_associated_profit" in df.columns:
        df["late_associated_profit"] = pd.to_numeric(
            df["late_associated_profit"], errors="coerce"
        ).fillna(0)
    else:
        df["late_associated_profit"] = 0

    # Risk score components
    rate_score = df["late_delivery_rate_pct"].clip(0, 100)

    volume_score = (
        df["total_items"].rank(pct=True) * 100
    )

    profit_score = (
        df["late_associated_profit"].clip(lower=0).rank(pct=True) * 100
    )

    # Weighted risk score
    df["risk_score"] = (
        rate_score * 0.60
        + volume_score * 0.25
        + profit_score * 0.15
    ).round(2)

    df["risk_level"] = df["risk_score"].apply(classify_risk)

    df["category"] = category

    df["entity"] = df[entity_col].astype(str)

    df["recommendation"] = df.apply(
        lambda row: generate_recommendation(
            category,
            row["entity"],
            row["late_delivery_rate_pct"]
        ),
        axis=1
    )

    result = df[
        [
            "category",
            "entity",
            "total_items",
            "late_items",
            "late_delivery_rate_pct",
            "late_associated_profit",
            "risk_score",
            "risk_level",
            "recommendation",
        ]
    ].copy()

    return result


def analyze_monthly_trend():
    path = RISK_DIR / "monthly_delivery_trends.csv"

    if not path.exists():
        return {"status": "Monthly report not found"}

    df = pd.read_csv(path)

    df["late_delivery_rate_pct"] = pd.to_numeric(
        df["late_delivery_rate_pct"], errors="coerce"
    )

    df = df.dropna(
        subset=["month", "late_delivery_rate_pct"]
    ).sort_values("month")

    if len(df) < 6:
        return {
            "status": "Not enough monthly records for trend comparison",
            "months_available": len(df),
        }

    previous = df["late_delivery_rate_pct"].iloc[-6:-3].mean()
    recent = df["late_delivery_rate_pct"].iloc[-3:].mean()

    change = recent - previous

    if change > 1:
        status = "Worsening"
        recommendation = (
            "Investigate the recent increase in late deliveries "
            "and review logistics capacity."
        )
    elif change < -1:
        status = "Improving"
        recommendation = (
            "Continue monitoring and maintain the improvements "
            "in delivery operations."
        )
    else:
        status = "Stable"
        recommendation = (
            "Continue monitoring delivery performance "
            "and investigate persistent delays."
        )

    return {
        "status": status,
        "previous_3_month_average_pct": round(previous, 2),
        "recent_3_month_average_pct": round(recent, 2),
        "change_percentage_points": round(change, 2),
        "recommendation": recommendation,
    }


def main():
    print("=" * 65)
    print("SUPPLYSENSE - RISK RECOMMENDATIONS ENGINE")
    print("=" * 65)

    all_results = []

    print("\nLoading risk analysis reports...\n")

    for category, filename in REPORTS.items():
        df = load_report(category, filename)

        result = calculate_risk(category, df)

        all_results.append(result)

    final_df = pd.concat(
        all_results, ignore_index=True
    )

    final_df = final_df.sort_values(
        "risk_score", ascending=False
    )

    # Save complete recommendations
    csv_path = OUTPUT_DIR / "risk_recommendations.csv"

    final_df.to_csv(csv_path, index=False)

    # Risk summary
    risk_counts = (
        final_df["risk_level"]
        .value_counts()
        .to_dict()
    )

    category_summary = {}

    for category in REPORTS:
        subset = final_df[
            final_df["category"] == category
        ]

        if subset.empty:
            continue

        highest = subset.loc[
            subset["risk_score"].idxmax()
        ]

        category_summary[category] = {
            "entities_analyzed": int(len(subset)),
            "high_risk_entities": int(
                (subset["risk_level"] == "High").sum()
            ),
            "highest_risk_entity": highest["entity"],
            "highest_risk_score": float(
                highest["risk_score"]
            ),
            "highest_late_delivery_rate_pct": float(
                highest["late_delivery_rate_pct"]
            ),
        }

    monthly_trend = analyze_monthly_trend()

    summary = {
        "project": "SupplySense",
        "module": "Risk Recommendations Engine",
        "total_entities_analyzed": int(len(final_df)),
        "risk_classification": {
            "High": "Risk score >= 70",
            "Medium": "Risk score >= 40 and < 70",
            "Low": "Risk score < 40",
        },
        "risk_counts": {
            level: int(risk_counts.get(level, 0))
            for level in ["High", "Medium", "Low"]
        },
        "category_summary": category_summary,
        "monthly_delivery_trend": monthly_trend,
        "top_10_risk_entities": final_df.head(10)[
            [
                "category",
                "entity",
                "risk_score",
                "risk_level",
                "late_delivery_rate_pct",
                "recommendation",
            ]
        ].to_dict(orient="records"),
    }

    json_path = OUTPUT_DIR / "risk_recommendations_summary.json"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4, ensure_ascii=False)

    # Display results
    print("\n" + "=" * 65)
    print("RISK ANALYSIS RESULTS")
    print("=" * 65)

    print(f"\nTotal entities analyzed: {len(final_df)}")

    print("\nRisk Classification:")
    for level in ["High", "Medium", "Low"]:
        print(f"{level}: {risk_counts.get(level, 0)}")

    print("\nTOP 10 HIGH-PRIORITY RISK ENTITIES")
    print("-" * 65)

    print(
        final_df.head(10)[
            [
                "category",
                "entity",
                "risk_score",
                "risk_level",
                "late_delivery_rate_pct",
            ]
        ].to_string(index=False)
    )

    print("\nMONTHLY DELIVERY TREND")
    print("-" * 65)
    print(json.dumps(monthly_trend, indent=4))

    print("\n" + "=" * 65)
    print("RISK RECOMMENDATIONS COMPLETED!")
    print("=" * 65)

    print(f"\nCSV saved: {csv_path}")
    print(f"JSON saved: {json_path}")


if __name__ == "__main__":
    main()
