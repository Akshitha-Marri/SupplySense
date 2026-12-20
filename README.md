# SupplySense — Global Supply Chain Digital Twin & Decision Intelligence System

An advanced supply chain analytics and decision intelligence platform built using Python, SQL, PostgreSQL, and Streamlit. SupplySense transforms historical supply chain data into actionable insights through demand forecasting, inventory optimization, delivery risk analysis, financial impact assessment, and executive decision support.

## Project Overview

SupplySense is an end-to-end data analytics portfolio project designed to help businesses understand supply chain performance, identify operational risks, forecast future demand, optimize inventory, and evaluate potential financial improvements.

The project combines data engineering, exploratory data analysis, advanced SQL, statistical forecasting, risk scoring, financial analytics, and interactive dashboard development.

## Business Problems Addressed

SupplySense focuses on the following business challenges:

1. Demand uncertainty and inaccurate forecasting.
2. Inventory shortages and excess inventory exposure.
3. Delivery and logistics performance risks.
4. Regional and product-level profitability differences.
5. Financial exposure associated with delivery-risk records.
6. Difficulty prioritizing operational improvements using data.

## Key Features and Intelligence Modules

### 1. Data Engineering and Database Integration

- Loaded and processed the DataCo Supply Chain dataset.
- Performed data cleaning and validation.
- Imported cleaned records into PostgreSQL.
- Built a structured analytical data pipeline.

### 2. Exploratory Data Analysis

- Analyzed sales and revenue performance.
- Examined product and category performance.
- Evaluated regional and market performance.
- Analyzed delivery and profitability patterns.
- Generated data quality and profiling reports.

### 3. SQL Business Intelligence

Developed SQL analyses covering:

- Sales performance.
- Product performance.
- Customer insights.
- Regional and market analysis.
- Delivery and logistics analysis.
- Inventory and product risk.
- Financial profitability.
- Executive business analysis.

### 4. Demand Forecasting Intelligence

- Analyzed historical monthly product demand.
- Developed forecasting models using Python and Statsmodels.
- Evaluated forecasting performance using RMSE and WAPE.
- Compared Holt-Winters and Seasonal Naive forecasting approaches.
- Selected models based on evaluation results.
- Generated six-month category-level demand forecasts.

### 5. Inventory Optimization Intelligence

- Calculated historical product demand metrics.
- Analyzed inventory requirements.
- Evaluated potential stock shortage exposure.
- Generated inventory optimization recommendations.
- Created supporting analytical visualizations.

### 6. Supply Chain Risk Intelligence

- Analyzed delivery and logistics risk patterns.
- Evaluated risk across relevant operational dimensions.
- Developed a project-specific risk scoring methodology.
- Classified risk entities into High, Medium, and Low categories.
- Generated risk recommendations and supporting reports.

**Data limitation:** The available dataset does not contain supplier identifiers. Therefore, the implemented risk analysis focuses on available delivery and logistics dimensions rather than claiming actual supplier-level reliability analysis.

### 7. Financial Impact Intelligence

- Calculated revenue and profitability metrics.
- Analyzed financial exposure associated with delivery-risk records.
- Compared financial performance across markets and products.
- Evaluated hypothetical financial improvement scenarios.
- Generated financial impact reports and visualizations.

Financial exposure represents associated historical financial values, not proven losses or guaranteed savings.

### 8. Executive Decision Intelligence Engine

Developed an analytical engine to prioritize business decisions using:

- Market-level financial priorities.
- Product category priorities.
- Delivery risk priorities.
- Demand forecast priorities.
- Management action recommendations.

The engine combines analytical outputs to help management identify areas that may require attention.

### 9. Interactive Streamlit Dashboard

Developed a dashboard with:

- Executive overview.
- Business performance KPIs.
- Risk analysis.
- Inventory analysis.
- Interactive filters.
- Charts and analytical tables.
- Management insights.

## Dashboard Screenshots

### Executive Overview

![SupplySense Overview - Executive KPIs and Demand Forecast](screenshots/overview_1.jpeg)

![SupplySense Overview - Inventory, Category and Financial Insights](screenshots/overview_2.jpeg)

### Inventory Analysis

![SupplySense Inventory Dashboard 1](screenshots/Inventory_1.jpeg)

![SupplySense Inventory Dashboard 2](screenshots/Inventory_2.jpeg)

### Risk Analysis

![SupplySense Risk Analysis Dashboard](screenshots/Risk%20Analysis.jpeg)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analytical engines |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical computations |
| PostgreSQL | Relational database |
| SQL | Business intelligence and analytical queries |
| Statsmodels | Statistical demand forecasting |
| Scikit-learn | Analytical and model evaluation support |
| Matplotlib | Data visualization |
| Plotly | Interactive dashboard visualizations |
| Streamlit | Interactive decision intelligence application |
| Git and GitHub | Version control and project hosting |

## Dataset

**Dataset:** DataCo Smart Supply Chain Dataset

The project uses historical supply chain data containing order, product, sales, delivery, market, and profitability information.

Dataset processing results:

- Original dataset records: 180,519.
- Cleaned PostgreSQL table records: 180,519.
- Analytical forecasting dataset records: 171,962.
- Historical demand analysis: 33 months.

The analytical dataset may contain fewer records than the original dataset because of processing and analysis requirements.

## Key Business Findings

| Metric | Result |
|---|---:|
| Total records | 180,519 |
| Total revenue | $36,784,735.01 |
| Total profit | $3,966,902.97 |
| Overall profit margin | 10.78% |
| Total orders | 65,752 |
| Average order value | $559.45 |
| Delivery-risk records | 98,977 |
| Delivery-risk record percentage | 54.83% |

Additional findings:

- Europe recorded the highest revenue among the analyzed markets.
- First Class had a high project-specific delivery risk score.
- Cleats had the highest six-month category demand forecast.
- Financial exposure was analyzed across products and markets.

**Note:** Delivery-risk records are based on the dataset's `Late_delivery_risk` flag. They should not automatically be interpreted as confirmed late deliveries.

## Project Architecture

```text
DataCo Supply Chain Dataset
          |
          v
Data Cleaning and Validation
          |
          v
PostgreSQL Database
          |
          v
SQL Business Intelligence
          |
          v
Python Analytical Engines
          |
          +----------------------+
          |                      |
          v                      v
Demand Forecasting       Inventory Optimization
          |                      |
          +----------+-----------+
                     |
                     v
             Risk Intelligence
                     |
                     v
            Financial Impact
                     |
                     v
        Executive Decision Engine
                     |
                     v
           Streamlit Dashboard
```

## Project Structure

```text
SupplySense/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── reports/
│   ├── forecasting/
│   ├── inventory/
│   ├── risk/
│   │   └── recommendations/
│   ├── financial_impact/
│   │   └── charts/
│   └── executive_decisions/
│
├── screenshots/
│   ├── overview_1.jpeg
│   ├── overview_2.jpeg
│   ├── Inventory_1.jpeg
│   ├── Inventory_2.jpeg
│   └── Risk Analysis.jpeg
│
├── sql/
│   ├── 01_sales_analysis.sql
│   ├── 02_product_performance.sql
│   ├── 03_market_regional_analysis.sql
│   ├── 04_customer_insights.sql
│   ├── 05_delivery_logistics_analysis.sql
│   ├── 06_inventory_product_risk.sql
│   ├── 07_financial_profitability_analysis.sql
│   └── 08_executive_business_analysis.sql
│
├── src/
│   ├── database_manager.py
│   ├── data_profiling.py
│   ├── exploratory_analysis.py
│   ├── demand_forecasting.py
│   ├── forecast_visualization.py
│   ├── inventory_optimization.py
│   ├── inventory_visualization.py
│   ├── supply_chain_risk.py
│   ├── risk_recommendations.py
│   ├── financial_impact_analysis.py
│   ├── financial_impact_visualization.py
│   └── executive_decision_engine.py
│
├── app.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation and Setup

### Prerequisites

- Python 3.13
- PostgreSQL
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/Akshitha-Marri/SupplySense
cd SupplySense
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE supplysense;
```

Configure the database connection using the credentials and connection settings required by the project.

### 5. Run the dashboard

From the project root directory:

```bash
streamlit run app.py
```

Open the local Streamlit address displayed in the terminal, usually:

```text
http://localhost:8501
```

**Note:** The analytical scripts can also be executed individually from the project root using Python.

## Important Project Limitations

- This project uses historical public dataset observations.
- Supplier-level analysis is not implemented because supplier identifiers are unavailable in the dataset.
- Forecasts are estimates based on historical patterns and are not guaranteed future demand.
- Risk scores are project-specific analytical scores, not certified industry standards.
- Financial exposure and improvement scenarios are estimates, not verified savings.
- The project is intended for analytical demonstration and portfolio purposes.

## Future Enhancements

- Integrate real-time supply chain data.
- Add supplier-level analysis when suitable supplier data becomes available.
- Develop an interactive what-if decision simulator.
- Add additional forecasting models and evaluation methods.
- Integrate Power BI reporting.
- Improve dashboard automation and deployment.

## Project Highlights

- End-to-end supply chain analytics pipeline.
- PostgreSQL-based business intelligence.
- Statistical demand forecasting with model evaluation.
- Inventory optimization and risk prioritization.
- Financial impact and executive decision intelligence.
- Interactive Streamlit dashboard.

## Author

Developed as an advanced Data Analytics and Decision Intelligence portfolio project.

**Project:** SupplySense  
**Domain:** Supply Chain Analytics and Business Intelligence  
**Primary Technologies:** Python, SQL, PostgreSQL, Streamlit