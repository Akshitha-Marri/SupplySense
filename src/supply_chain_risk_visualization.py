
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# SUPPLYSENSE - SUPPLY CHAIN RISK VISUALIZATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RISK_DIR = PROJECT_ROOT / "reports" / "risk"
FIGURES_DIR = RISK_DIR / "figures"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_report(filename):
    file_path = RISK_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Required report not found: {file_path}")

    return pd.read_csv(file_path)


def save_chart(filename):
    output_path = FIGURES_DIR / filename
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Created: {filename}")


def create_horizontal_bar_chart(
    dataframe,
    category_column,
    value_column,
    title,
    xlabel,
    filename,
    top_n=None
):
    data = dataframe.copy()

    data[value_column] = pd.to_numeric(
        data[value_column], errors="coerce"
    )
    data = data.dropna(subset=[category_column, value_column])

    if top_n is not None:
        data = data.nlargest(top_n, value_column)

    data = data.sort_values(value_column, ascending=True)

    plt.figure(figsize=(12, 7))
    plt.barh(data[category_column].astype(str), data[value_column])

    plt.title(title, fontsize=15, fontweight="bold")
    plt.xlabel(xlabel)
    plt.ylabel("")
    plt.grid(axis="x", alpha=0.3)

    save_chart(filename)


def main():
    print("=" * 65)
    print("SUPPLYSENSE - SUPPLY CHAIN RISK VISUALIZATION")
    print("=" * 65)

    print("\nLoading risk analysis reports...")

    shipping = load_report("shipping_mode_risk.csv")
    market = load_report("market_delivery_risk.csv")
    regional = load_report("regional_delivery_risk.csv")
    country = load_report("country_delivery_risk.csv")
    product = load_report("product_delivery_risk.csv")
    monthly = load_report("monthly_delivery_trends.csv")

    print("All six reports loaded successfully.")

    # 1. Shipping mode risk
    print("\n1. Creating shipping mode risk chart...")

    create_horizontal_bar_chart(
        shipping,
        "Shipping Mode",
        "late_delivery_rate_pct",
        "Late Delivery Rate by Shipping Mode",
        "Late Delivery Rate (%)",
        "01_shipping_mode_risk.png"
    )

    # 2. Market risk
    print("\n2. Creating market risk chart...")

    create_horizontal_bar_chart(
        market,
        "Market",
        "late_delivery_rate_pct",
        "Late Delivery Rate by Market",
        "Late Delivery Rate (%)",
        "02_market_delivery_risk.png"
    )

    # 3. Regional risk
    print("\n3. Creating regional risk chart...")

    create_horizontal_bar_chart(
        regional,
        "Order Region",
        "late_delivery_rate_pct",
        "Top 10 Regions by Late Delivery Rate",
        "Late Delivery Rate (%)",
        "03_regional_delivery_risk.png",
        top_n=10
    )

    # 4. Country risk
    print("\n4. Creating country risk chart...")

    create_horizontal_bar_chart(
        country,
        "Order Country",
        "late_delivery_rate_pct",
        "Top 10 Countries by Late Delivery Rate",
        "Late Delivery Rate (%)",
        "04_country_delivery_risk.png",
        top_n=10
    )

    # 5. Product risk
    print("\n5. Creating product risk chart...")

    create_horizontal_bar_chart(
        product,
        "Product Name",
        "late_delivery_rate_pct",
        "Top 10 Products by Late Delivery Rate",
        "Late Delivery Rate (%)",
        "05_product_delivery_risk.png",
        top_n=10
    )

    # 6. Monthly delivery trend
    print("\n6. Creating monthly delivery trend chart...")

    monthly["month"] = pd.to_datetime(
        monthly["month"], errors="coerce"
    )

    monthly["late_delivery_rate_pct"] = pd.to_numeric(
        monthly["late_delivery_rate_pct"], errors="coerce"
    )

    monthly = monthly.dropna(
        subset=["month", "late_delivery_rate_pct"]
    ).sort_values("month")

    plt.figure(figsize=(13, 6))

    plt.plot(
        monthly["month"],
        monthly["late_delivery_rate_pct"],
        marker="o",
        linewidth=2
    )

    plt.title(
        "Monthly Late Delivery Rate Trend",
        fontsize=15,
        fontweight="bold"
    )
    plt.xlabel("Month")
    plt.ylabel("Late Delivery Rate (%)")
    plt.xticks(rotation=45)
    plt.grid(alpha=0.3)

    save_chart("06_monthly_delivery_risk_trend.png")

    # Final verification
    print("\n" + "=" * 65)
    print("RISK VISUALIZATION COMPLETED!")
    print("=" * 65)

    generated_files = list(FIGURES_DIR.glob("*.png"))

    print(f"\nTotal charts created: {len(generated_files)}")
    print(f"Charts saved in: {FIGURES_DIR}")

    for file in sorted(generated_files):
        print(f" - {file.name}")


if __name__ == "__main__":
    main()
