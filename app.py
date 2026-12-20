
from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# SUPPLYSENSE - EXECUTIVE DASHBOARD
# ============================================================

st.set_page_config(
    page_title="SupplySense | Supply Chain Analytics",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"

FIN_DIR = REPORTS / "financial_impact"
RISK_DIR = REPORTS / "risk" / "recommendations"
FORECAST_DIR = REPORTS / "forecasting"
DECISION_DIR = REPORTS / "executive_decisions"
INVENTORY_DIR = REPORTS / "inventory"


# ============================================================
# SESSION STATE
# ============================================================

if "active_section" not in st.session_state:
    st.session_state.active_section = "Overview"

if "risk_filter" not in st.session_state:
    st.session_state.risk_filter = "All"


def set_risk_filter(level):
    st.session_state.risk_filter = level


def set_dashboard_section(section):
    st.session_state.active_section = section


def refresh_dashboard():
    st.cache_data.clear()
    st.rerun()


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data
def load_csv(path_string):
    path = Path(path_string)

    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)
    except Exception as error:
        st.error(f"Unable to read {path.name}: {error}")
        return pd.DataFrame()


@st.cache_data
def load_json(path_string):
    path = Path(path_string)

    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as error:
        st.error(f"Unable to read {path.name}: {error}")
        return {}


financial = load_json(
    str(FIN_DIR / "financial_impact_summary.json")
)

market = load_csv(
    str(FIN_DIR / "market_financial_impact.csv")
)

products = load_csv(
    str(FIN_DIR / "product_financial_impact.csv")
)

risk = load_csv(
    str(RISK_DIR / "risk_recommendations.csv")
)

forecast = load_csv(
    str(FORECAST_DIR / "demand_forecast.csv")
)

monthly_history = load_csv(
    str(FORECAST_DIR / "monthly_demand_history.csv")
)

management = load_csv(
    str(DECISION_DIR / "executive_management_actions.csv")
)

inventory = pd.DataFrame()

if INVENTORY_DIR.exists():
    for file in INVENTORY_DIR.glob("*.csv"):
        candidate = load_csv(str(file))

        if not candidate.empty:
            inventory = candidate
            break


# ============================================================
# DATA VALIDATION
# ============================================================

missing = []

if not financial:
    missing.append("financial_impact_summary.json")

if market.empty:
    missing.append("market_financial_impact.csv")

if products.empty:
    missing.append("product_financial_impact.csv")

if risk.empty:
    missing.append("risk_recommendations.csv")

if forecast.empty:
    missing.append("demand_forecast.csv")

if missing:
    st.error("Required SupplySense report files are missing.")

    for filename in missing:
        st.write(f"- {filename}")

    st.stop()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_number(data, key):
    try:
        return float(data.get(key, 0))
    except (ValueError, TypeError):
        return 0.0


def money(value):
    return f"${value:,.2f}"


def panel_title(title, subtitle=""):
    st.markdown(
        f"""
        <div class="panel-title">{title}</div>
        <div class="panel-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig, height=270):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=12, t=12, b=8),
        font=dict(
            family="Arial",
            size=10,
            color="#667085"
        ),
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            title=""
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#EDF0F3",
            zeroline=False,
            title=""
        )
    )

    return fig


def metric_card(label, value, note, symbol):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">
                {label}
                <span class="metric-symbol">{symbol}</span>
            </div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# CSS DESIGN
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* {
    font-family: Inter, Arial, sans-serif;
}

.stApp {
    background: #F7F8FA;
    color: #202B3A;
}

.block-container {
    padding: 0.7rem 1rem 1rem 1rem;
    max-width: 1900px;
}


/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #19283E;
    min-width: 235px;
    max-width: 235px;
}

[data-testid="stSidebar"] > div:first-child {
    background: #19283E;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .sidebar-brand,
[data-testid="stSidebar"] .sidebar-caption,
[data-testid="stSidebar"] .sidebar-heading {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] hr {
    border-color: #607087;
}


/* DROPDOWN LABELS */

[data-testid="stSidebar"] [data-testid="stSelectbox"] label {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}


/* DROPDOWN CONTROL */

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] {
    background-color: #FFFFFF !important;
    color: #000000 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 6px !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-testid="stSelectbox"] [class*="singleValue"],
[data-testid="stSidebar"] [data-testid="stSelectbox"] [class*="valueContainer"] {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] svg {
    color: #000000 !important;
    fill: #000000 !important;
}


/* DROPDOWN OPTIONS */

[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="popover"] ul,
[role="listbox"] {
    background-color: #FFFFFF !important;
}

[data-baseweb="popover"] [role="option"],
[role="listbox"] [role="option"] {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

[data-baseweb="popover"] [role="option"] *,
[role="listbox"] [role="option"] * {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

[data-baseweb="popover"] [role="option"]:hover,
[role="listbox"] [role="option"]:hover {
    background-color: #E5E7EB !important;
    color: #000000 !important;
}

[data-baseweb="popover"] [aria-selected="true"],
[role="listbox"] [aria-selected="true"] {
    background-color: #DCE6F1 !important;
    color: #000000 !important;
}


/* SIDEBAR BRAND */

.sidebar-brand {
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 1px;
    padding-top: 12px;
}

.sidebar-caption {
    font-size: 9px;
    letter-spacing: 1px;
    color: #B9C5D4 !important;
    margin-bottom: 22px;
}

.sidebar-heading {
    font-size: 12px;
    font-weight: 700;
    border-bottom: 1px solid #718096;
    padding-bottom: 9px;
    margin-top: 15px;
    margin-bottom: 12px;
}


/* SIDEBAR BUTTONS */

[data-testid="stSidebar"] .stButton button {
    width: 100%;
    min-height: 42px;
    border-radius: 7px;
    border: 1px solid #50627A;
    background: #263950;
    color: white !important;
    font-size: 12px;
    font-weight: 600;
    text-align: left;
    margin-bottom: 7px;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #3B526F;
    border-color: #8FA5BF;
    color: white !important;
}


/* HEADER */

.top-header {
    background: white;
    border: 1px solid #E1E5EA;
    border-radius: 9px;
    padding: 12px 16px;
    margin-bottom: 12px;
}

.brand-box {
    border-right: 1px solid #D7DCE3;
    padding: 10px 8px;
    color: #273448;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 1px;
}

.dashboard-heading {
    text-align: center;
    font-size: 27px;
    font-weight: 800;
    color: #20252D;
}

.dashboard-subheading {
    text-align: center;
    color: #69717D;
    font-size: 12px;
}


/* RISK BUTTONS */

div[data-testid="stHorizontalBlock"] .st-key-risk_high button {
    background: #FCEBEC !important;
    color: #B33B42 !important;
    border: 1px solid #E7B7BA !important;
}

div[data-testid="stHorizontalBlock"] .st-key-risk_medium button {
    background: #FFF5DD !important;
    color: #9A6B13 !important;
    border: 1px solid #E9D49B !important;
}

div[data-testid="stHorizontalBlock"] .st-key-risk_low button {
    background: #E5F5EF !important;
    color: #187C62 !important;
    border: 1px solid #B4DDCE !important;
}


/* KPI CARDS */

.metric-card {
    height: 122px;
    background: white;
    border: 1px solid #DDE2E8;
    border-radius: 12px;
    padding: 15px;
    box-shadow: 0 2px 5px rgba(20,35,55,.035);
}

.metric-label {
    font-size: 11px;
    color: #788391;
}

.metric-symbol {
    float: right;
    color: #263950;
    font-size: 18px;
    font-weight: 700;
}

.metric-value {
    font-size: 25px;
    font-weight: 750;
    color: #202833;
    margin-top: 10px;
}

.metric-note {
    font-size: 10px;
    color: #8B95A2;
    margin-top: 8px;
}


/* PANELS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #DDE2E8;
    border-radius: 12px;
    padding: 4px;
    box-shadow: 0 2px 5px rgba(20,35,55,.025);
}

.panel-title {
    font-size: 14px;
    font-weight: 750;
    color: #283448;
    margin-bottom: 4px;
}

.panel-subtitle {
    font-size: 10px;
    color: #8A94A1;
    margin-bottom: 10px;
}


/* FOOTER */

.footer {
    font-size: 9px;
    color: #98A1AD;
    text-align: right;
    padding-top: 10px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">◈ SUPPLYSENSE</div>
    <div class="sidebar-caption">
    GLOBAL SUPPLY CHAIN INTELLIGENCE
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-heading">Dashboards</div>',
        unsafe_allow_html=True
    )

    st.button(
        "▣   Overview",
        key="nav_overview",
        use_container_width=True,
        on_click=set_dashboard_section,
        args=("Overview",)
    )

    st.button(
        "⌖   Risk Analysis",
        key="nav_risk",
        use_container_width=True,
        on_click=set_dashboard_section,
        args=("Risk Analysis",)
    )

    st.button(
        "▤   Inventory",
        key="nav_inventory",
        use_container_width=True,
        on_click=set_dashboard_section,
        args=("Inventory",)
    )

    st.markdown(
        '<div class="sidebar-heading">Filters</div>',
        unsafe_allow_html=True
    )

    # YEAR FILTER

    years = ["All"]

    if "month" in forecast.columns:
        dates = pd.to_datetime(
            forecast["month"],
            errors="coerce"
        )

        years += [
            str(year)
            for year in sorted(
                dates.dropna().dt.year.unique()
            )
        ]

    selected_year = st.selectbox(
        "Year",
        years,
        key="year_filter"
    )

    # CATEGORY FILTER

    categories = ["All"]

    if "category" in forecast.columns:
        categories += sorted(
            forecast["category"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

    selected_category = st.selectbox(
        "Category",
        categories,
        key="category_filter"
    )

    # REGION FILTER

    regions = ["All"]

    if "Market" in market.columns:
        regions += sorted(
            market["Market"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

    selected_region = st.selectbox(
        "Region",
        regions,
        key="region_filter"
    )

    st.markdown(
        '<div class="sidebar-heading">Others</div>',
        unsafe_allow_html=True
    )

    st.button(
        "ⓘ   About SupplySense",
        key="nav_about",
        use_container_width=True,
        on_click=set_dashboard_section,
        args=("About",)
    )

    # REFRESH BUTTON

    st.button(
        "↻   Refresh Dashboard",
        key="nav_refresh",
        on_click=refresh_dashboard,
        use_container_width=True
    )

    st.markdown("""
    <div style="font-size:9px;color:#B9C5D4;padding-top:20px;">
    SUPPLYSENSE ANALYTICS<br>
    DataCo Supply Chain Dataset
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="top-header">',
    unsafe_allow_html=True
)

brand, heading, statuses = st.columns(
    [1.1, 2.5, 1.35]
)

with brand:

    st.markdown("""
    <div class="brand-box">
    ◈ SUPPLYSENSE<br>
    <span style="font-size:8px;color:#8993A0;">
    GLOBAL COMMAND CENTER
    </span>
    </div>
    """, unsafe_allow_html=True)

with heading:

    st.markdown("""
    <div class="dashboard-heading">Supply Chain Analytics</div>
    <div class="dashboard-subheading">
    Logistics · Inventory · Fulfilment · Demand · Risk
    </div>
    """, unsafe_allow_html=True)

with statuses:

    h, m, l = st.columns(3)

    h.button(
        "High",
        key="risk_high",
        use_container_width=True,
        on_click=set_risk_filter,
        args=("High",)
    )

    m.button(
        "Medium",
        key="risk_medium",
        use_container_width=True,
        on_click=set_risk_filter,
        args=("Medium",)
    )

    l.button(
        "Low",
        key="risk_low",
        use_container_width=True,
        on_click=set_risk_filter,
        args=("Low",)
    )

    st.caption(
        "Selected: " + st.session_state.risk_filter
    )

st.markdown(
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# APPLY FILTERS
# ============================================================

filtered_market = market.copy()
filtered_products = products.copy()
filtered_forecast = forecast.copy()
filtered_risk = risk.copy()


if (
    selected_region != "All"
    and "Market" in filtered_market.columns
):
    filtered_market = filtered_market[
        filtered_market["Market"] == selected_region
    ]


if selected_category != "All":

    if "Category Name" in filtered_products.columns:
        filtered_products = filtered_products[
            filtered_products["Category Name"] == selected_category
        ]

    if "category" in filtered_forecast.columns:
        filtered_forecast = filtered_forecast[
            filtered_forecast["category"] == selected_category
        ]


if (
    selected_year != "All"
    and "month" in filtered_forecast.columns
):
    dates = pd.to_datetime(
        filtered_forecast["month"],
        errors="coerce"
    )

    filtered_forecast = filtered_forecast[
        dates.dt.year == int(selected_year)
    ]


if st.session_state.risk_filter != "All":

    filtered_risk = filtered_risk[
        filtered_risk["risk_level"]
        .astype(str)
        .str.strip()
        .str.lower()
        == st.session_state.risk_filter.lower()
    ]


# ============================================================
# OVERVIEW PAGE
# ============================================================

if st.session_state.active_section == "Overview":

    revenue = get_number(financial, "total_revenue")
    profit = get_number(financial, "total_profit")

    margin = get_number(
        financial,
        "overall_profit_margin_percentage"
    )

    risk_records = get_number(
        financial,
        "delivery_risk_records"
    )

    exposure = get_number(
        financial,
        "estimated_profit_exposure"
    )

    # KPI CARDS

    k1, k2, k3, k4, k5 = st.columns(5, gap="small")

    with k1:
        metric_card(
            "Total Revenue",
            f"${revenue / 1_000_000:.2f}M",
            "Historical sales value",
            "◆"
        )

    with k2:
        metric_card(
            "Total Profit",
            f"${profit / 1_000_000:.2f}M",
            "Historical profit",
            "◈"
        )

    with k3:
        metric_card(
            "Profit Margin",
            f"{margin:.2f}%",
            "Overall profit margin",
            "◉"
        )

    with k4:
        metric_card(
            "Delivery Risk",
            f"{risk_records:,.0f}",
            "Risk-flagged records",
            "◷"
        )

    with k5:
        metric_card(
            "Profit Exposure",
            f"${exposure / 1_000_000:.2f}M",
            "Associated with risk records",
            "◇"
        )

    st.markdown(
        "<div style='height:10px'></div>",
        unsafe_allow_html=True
    )

    # MIDDLE ROW

    left, right = st.columns(
        [1.55, 1],
        gap="small"
    )

    with left:

        with st.container(border=True):

            panel_title(
                "Demand Trend & Forecast",
                "Monthly demand from the forecasting engine"
            )

            if (
                not filtered_forecast.empty
                and "month" in filtered_forecast.columns
                and "forecast_units" in filtered_forecast.columns
            ):

                chart_data = filtered_forecast.copy()

                chart_data["month"] = pd.to_datetime(
                    chart_data["month"],
                    errors="coerce"
                )

                chart_data = chart_data.dropna(
                    subset=["month"]
                )

                trend = (
                    chart_data.groupby(
                        "month",
                        as_index=False
                    )["forecast_units"].sum()
                )

                fig = px.line(
                    trend,
                    x="month",
                    y="forecast_units",
                    markers=True,
                    color_discrete_sequence=["#2DB49D"]
                )

                style_chart(fig, 270)

                fig.update_traces(
                    line_width=2.7,
                    marker_size=5
                )

                fig.update_layout(
                    yaxis_title="Forecast units"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

            else:

                st.info(
                    "No forecast data for selected filters."
                )

    with right:

        with st.container(border=True):

            panel_title(
                "Inventory Health & Product Priorities",
                "Available inventory and product performance"
            )

            if not inventory.empty:

                st.dataframe(
                    inventory.head(8),
                    use_container_width=True,
                    hide_index=True,
                    height=245
                )

            elif not filtered_products.empty:

                columns = [
                    col for col in [
                        "Category Name",
                        "total_revenue",
                        "estimated_profit_exposure",
                        "profit_margin_percentage"
                    ]
                    if col in filtered_products.columns
                ]

                if columns:

                    st.dataframe(
                        filtered_products[columns].head(8),
                        use_container_width=True,
                        hide_index=True,
                        height=245
                    )

                else:

                    st.info(
                        "No compatible inventory columns found."
                    )

            else:

                st.info("No inventory data available.")

            st.caption(
                "Warehouse-level metrics are not fabricated."
            )

    st.markdown(
        "<div style='height:8px'></div>",
        unsafe_allow_html=True
    )

    # BOTTOM ROW

    c1, c2, c3 = st.columns(
        [1, 1.65, 1.35],
        gap="small"
    )

    # CATEGORY PERFORMANCE

    with c1:

        with st.container(border=True):

            panel_title(
                "Category Performance",
                "Revenue by product category"
            )

            if (
                not filtered_products.empty
                and "Category Name" in filtered_products.columns
                and "total_revenue" in filtered_products.columns
            ):

                top = filtered_products.nlargest(
                    7,
                    "total_revenue"
                ).sort_values("total_revenue")

                fig = px.bar(
                    top,
                    x="total_revenue",
                    y="Category Name",
                    orientation="h",
                    color_discrete_sequence=["#259B87"]
                )

                style_chart(fig, 270)

                fig.update_layout(
                    xaxis_title="Revenue ($)",
                    yaxis_title=""
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

    # DELIVERY RISK

    with c2:

        with st.container(border=True):

            panel_title(
                "Delivery Risk Analysis",
                "Risk distribution across analysed entities"
            )

            if "risk_level" in filtered_risk.columns:

                counts = (
                    filtered_risk["risk_level"]
                    .astype(str)
                    .str.strip()
                    .str.title()
                    .value_counts()
                    .reindex(["High", "Medium", "Low"])
                    .fillna(0)
                    .reset_index()
                )

                counts.columns = [
                    "Risk Level",
                    "Entities"
                ]

                colors = {
                    "High": "#C85B60",
                    "Medium": "#E6B34E",
                    "Low": "#2DAA91"
                }

                fig = go.Figure()

                fig.add_trace(
                    go.Bar(
                        x=counts["Risk Level"],
                        y=counts["Entities"],
                        marker_color=[
                            colors[level]
                            for level in counts["Risk Level"]
                        ],
                        text=counts["Entities"],
                        textposition="outside"
                    )
                )

                style_chart(fig, 235)

                fig.update_layout(
                    xaxis_title="Risk level",
                    yaxis_title="Number of entities"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

                st.caption(
                    f"Showing {st.session_state.risk_filter} "
                    f"risk records. Rows: {len(filtered_risk):,}"
                )

            else:

                st.info(
                    "Risk level column unavailable."
                )

    # FINANCIAL EXPOSURE

    with c3:

        with st.container(border=True):

            panel_title(
                "Financial Exposure",
                "Associated profit exposure by category"
            )

            if (
                not filtered_products.empty
                and "estimated_profit_exposure" in filtered_products.columns
                and "Category Name" in filtered_products.columns
            ):

                top_exposure = filtered_products.nlargest(
                    7,
                    "estimated_profit_exposure"
                ).sort_values("estimated_profit_exposure")

                fig = px.bar(
                    top_exposure,
                    x="estimated_profit_exposure",
                    y="Category Name",
                    orientation="h",
                    color_discrete_sequence=["#C65A5F"]
                )

                style_chart(fig, 270)

                fig.update_layout(
                    xaxis_title="Exposure ($)",
                    yaxis_title=""
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

    # MANAGEMENT ACTIONS

    st.markdown(
        "<div style='height:8px'></div>",
        unsafe_allow_html=True
    )

    with st.container(border=True):

        panel_title(
            "Management Action Priorities",
            "Recommendations from the Executive Decision Intelligence Engine"
        )

        if not management.empty:

            st.dataframe(
                management,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No management actions available."
            )


# ============================================================
# RISK ANALYSIS PAGE
# ============================================================

elif st.session_state.active_section == "Risk Analysis":

    st.title("Supply Chain Risk Analysis")

    st.caption(
        "Explore recommendations using the High, Medium and Low buttons."
    )

    st.markdown(
        f"### Active filter: {st.session_state.risk_filter}"
    )

    if "risk_level" in filtered_risk.columns:

        all_counts = (
            risk["risk_level"]
            .astype(str)
            .str.strip()
            .str.title()
            .value_counts()
        )

        a, b, c = st.columns(3)

        a.metric(
            "High Risk",
            int(all_counts.get("High", 0))
        )

        b.metric(
            "Medium Risk",
            int(all_counts.get("Medium", 0))
        )

        c.metric(
            "Low Risk",
            int(all_counts.get("Low", 0))
        )

        st.subheader(
            "Filtered Risk Recommendations"
        )

        st.dataframe(
            filtered_risk,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Displayed records: {len(filtered_risk):,} "
            f"out of {len(risk):,}"
        )

    else:

        st.warning(
            "Risk-level column is unavailable."
        )


# ============================================================
# INVENTORY PAGE
# ============================================================

elif st.session_state.active_section == "Inventory":

    st.title("Inventory & Product Analysis")

    if not inventory.empty:

        st.subheader(
            "Inventory Optimization Report"
        )

        st.dataframe(
            inventory,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No inventory CSV found in reports/inventory."
        )

    st.subheader(
        "Product Financial Performance"
    )

    st.dataframe(
        filtered_products,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# ABOUT PAGE
# ============================================================

elif st.session_state.active_section == "About":

    st.title("About SupplySense")

    st.markdown("""
    **SupplySense — Global Supply Chain Digital Twin
    & Decision Intelligence System**

    An integrated supply-chain analytics platform built with:

    - Python
    - PostgreSQL
    - SQL
    - Pandas
    - Machine Learning
    - Streamlit
    - Plotly

    **Analytics modules**

    - Sales and profitability
    - Product and market performance
    - Demand forecasting
    - Inventory optimization
    - Supply chain risk
    - Financial impact
    - Executive decision intelligence
    """)


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="footer">
SUPPLYSENSE | GLOBAL SUPPLY CHAIN DIGITAL TWIN
| PYTHON · POSTGRESQL · STREAMLIT · PLOTLY
</div>
""", unsafe_allow_html=True)
