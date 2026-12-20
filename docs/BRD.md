# SupplySense — Business Requirements Document

**Project Name:** SupplySense — Global Supply Chain Digital Twin & Decision Intelligence System

**Document Version:** 1.0

**Project Category:** Advanced Data Analytics and Decision Intelligence

**Status:** Initial Requirements

---

## 1. Executive Summary

SupplySense is an integrated supply chain analytics and decision intelligence platform designed to help organizations understand supply chain performance, forecast future demand, identify supplier and logistics risks, optimize inventory, and evaluate the financial impact of operational decisions.

The project combines data engineering, SQL analytics, Python-based analytical models, Power BI dashboards, and an interactive decision simulator.

The system will use suitable public datasets and clearly labelled synthetic supporting data.

## 2. Problem Statement

Modern supply chains involve suppliers, products, warehouses, transportation networks, and customer orders.

Businesses face several challenges:

1. Demand fluctuations make inventory planning difficult.
2. Supplier delays disrupt procurement and product availability.
3. Poor inventory allocation causes shortages and excess stock.
4. Transportation delays and increasing costs affect profitability.
5. Disconnected data makes it difficult to understand overall performance.
6. Managers lack tools to compare alternative decisions before implementing them.

These challenges can result in operational inefficiencies, delayed deliveries, unnecessary expenses, and potential lost sales.

## 3. Proposed Solution

SupplySense will integrate relevant supply chain information into a structured analytical platform.

It will provide five major intelligence modules.

### 3.1 Demand Forecasting Intelligence

- Analyze historical demand.
- Identify trends and seasonal patterns.
- Forecast future product demand.
- Compare forecasting models.
- Measure forecasting accuracy.
- Identify potential shortage exposure.

### 3.2 Supplier and Logistics Risk Intelligence

- Analyze supplier delivery performance.
- Calculate average lead times.
- Identify recurring delivery delays.
- Analyze transportation costs.
- Highlight suppliers and routes requiring investigation.

### 3.3 Inventory Optimization Intelligence

- Analyze inventory across products and warehouses.
- Identify potential stockouts.
- Identify excess inventory.
- Calculate safety stock and reorder points where data permits.
- Evaluate inventory turnover.
- Identify potential stock redistribution opportunities.

### 3.4 Financial Impact Intelligence

- Analyze procurement expenditure.
- Analyze transportation expenses.
- Estimate inventory holding costs.
- Estimate potential revenue exposure from shortages.
- Compare the financial implications of alternative strategies.

### 3.5 Digital Twin and Decision Simulator

- Represent the analytical supply chain using available data and documented assumptions.
- Allow users to modify demand, supplier lead times, inventory and transportation assumptions.
- Calculate projected operational outcomes.
- Compare alternative procurement and inventory strategies.
- Present estimated cost and service-level differences.

The initial version will be an analytical simulation prototype rather than a live operational digital twin.

## 4. Business Objectives

- Improve supply chain visibility.
- Support better demand planning.
- Identify supplier and logistics risks.
- Reduce inventory imbalance.
- Understand operational and financial exposure.
- Support evidence-based management decisions.
- Compare alternative supply chain strategies.

## 5. Target Users

| User | Requirement |
|---|---|
| Supply Chain Manager | Monitor overall performance |
| Procurement Manager | Evaluate supplier reliability |
| Inventory Manager | Monitor stock availability |
| Logistics Manager | Analyze delivery performance |
| Finance Manager | Understand operational costs |
| Executive Management | Evaluate strategic scenarios |

## 6. Key Performance Indicators

| KPI | Description |
|---|---|
| On-Time Delivery Rate | Percentage of deliveries completed on time |
| Average Lead Time | Average time required for delivery |
| Forecast WAPE | Weighted Absolute Percentage Error |
| Stockout Rate | Frequency of inventory shortages |
| Inventory Turnover | Rate at which inventory is sold or consumed |
| Fill Rate | Percentage of demand fulfilled |
| Freight Cost | Transportation expenditure |
| Supplier Risk Score | Analytical supplier risk indicator |
| Potential Revenue Exposure | Estimated sales value at risk |
| Scenario Cost Difference | Difference in estimated costs between scenarios |

Final KPI definitions will be documented after dataset inspection.

## 7. Technical Requirements

| Technology | Purpose |
|---|---|
| Python | Data processing and analytics |
| Pandas | Data manipulation |
| NumPy | Numerical analysis |
| PostgreSQL | Relational database |
| SQL | Advanced analytical queries |
| Scikit-learn | Machine learning where appropriate |
| Statsmodels | Statistical forecasting |
| Power BI | Business dashboards |
| DAX | Business calculations |
| Streamlit | Interactive application |
| Git and GitHub | Version control |

## 8. Data Requirements

The proposed data domains include:

- Products
- Product categories
- Suppliers
- Purchase orders
- Warehouses
- Inventory
- Customer orders
- Demand history
- Shipments
- Transportation routes
- Financial costs

Data sources will be inspected before finalizing the database structure.

Missing historical information will not be presented as genuine observations. Synthetic data will be clearly labelled.

## 9. Functional Requirements

The system must support:

1. Dataset ingestion.
2. Data cleaning and transformation.
3. Data quality validation.
4. PostgreSQL storage.
5. Advanced SQL analysis.
6. Supply chain KPI calculations.
7. Demand forecasting.
8. Supplier risk analysis.
9. Logistics performance analysis.
10. Inventory optimization.
11. Financial impact estimation.
12. Scenario simulation.
13. Interactive dashboards and reports.

## 10. Non-Functional Requirements

- Reproducible data pipelines.
- Accurate and testable KPI calculations.
- Documented assumptions.
- Maintainable code.
- Transparent data lineage.
- Clear distinction between real and synthetic data.
- Appropriate model evaluation.
- Professional documentation.

## 11. Success Criteria

The project should demonstrate:

- A documented and validated data foundation.
- A structured PostgreSQL analytical database.
- Reproducible ETL pipelines.
- Advanced SQL business analysis.
- Forecasting with baseline comparisons.
- Supplier, logistics and inventory analytics.
- Tested financial calculations.
- A functioning decision simulator.
- Professional Power BI dashboards.
- Complete technical documentation.

## 12. Project Limitations

- Public datasets may come from different organizations and geographies.
- Some operational fields may not be available.
- Synthetic supporting data will be disclosed.
- Forecasts and risk scores are estimates.
- Financial exposure is not necessarily an actual accounting loss.
- The first digital twin is a prototype, not a live production system.

---

**End of Document**