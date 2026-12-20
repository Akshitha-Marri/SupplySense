# SupplySense — Data Source Register

**Version:** 1.0  
**Status:** Initial dataset selection

## 1. Purpose

This document records the datasets selected for SupplySense, their intended analytical use, limitations, and source information.

## 2. Dataset 1 — DataCo Smart Supply Chain

**Role:** Primary operational dataset.

**Source:** Kaggle — DataCo Smart Supply Chain for Big Data Analysis

**URL:** https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis

**Expected analytical fields:**
- Order identifiers and order dates
- Product and category information
- Customer order geography
- Shipping mode
- Actual and scheduled shipping duration
- Delivery status
- Sales, discounts and profit-related fields

**Planned use:**
- Delivery performance analysis
- Shipping mode comparisons
- Sales and profitability analysis
- Regional operational analysis
- Logistics performance indicators

**Known limitations:**
- Does not provide a complete supplier procurement history.
- Does not provide reliable warehouse inventory snapshots.
- Does not independently support a complete inventory optimization model.
- Customer-related fields will be reviewed and unnecessary sensitive fields excluded.

## 3. Dataset 2 — Walmart M5 Forecasting

**Role:** Demand forecasting analytical dataset.

**Source:** Kaggle — M5 Forecasting Accuracy Competition

**URL:** https://www.kaggle.com/competitions/m5-forecasting-accuracy/data

**Expected files:**
- calendar.csv
- sales_train_validation.csv
- sales_train_evaluation.csv
- sell_prices.csv
- sample_submission.csv

**Planned use:**
- Daily product demand analysis
- Store-level demand analysis
- Calendar and seasonal pattern analysis
- Price-related demand analysis
- Forecasting model development
- Forecast accuracy evaluation

**Known limitations:**
- Historical sales do not represent on-hand inventory.
- The dataset is specific to Walmart stores and products.
- It is a separate analytical case study from DataCo.
- The competition rules and usage conditions must be reviewed.

## 4. Supporting Synthetic Data

Synthetic supporting data may be created for business domains that are not adequately represented in the public datasets.

Potential domains:
- Suppliers
- Supplier contracts
- Purchase orders
- Warehouse inventory
- Inventory movements
- Replenishment policies
- Supplier lead-time scenarios
- Operational cost assumptions

All synthetic records will be explicitly labelled and documented.

They will not be presented as real company observations.

## 5. Data Integration Policy

DataCo and M5 will remain separate analytical source domains.

They will not be directly joined using invented relationships.

Shared analytical concepts such as product demand, delivery performance and operational KPIs may be compared where definitions are compatible.

Synthetic data will only be connected to a source domain through documented relationships and assumptions.

## 6. Data Quality Checks

Before analytical use, each dataset will be inspected for:

- Row and column counts
- Column names and data types
- Missing values
- Duplicate records
- Primary key uniqueness
- Invalid dates
- Inconsistent categories
- Unexpected numeric values
- Referential integrity
- Sensitive or unnecessary fields

## 7. Selection Status

| Dataset | Purpose | Status |
|---|---|---|
| DataCo | Operational analysis | Selected for inspection |
| Walmart M5 | Demand forecasting | Selected for inspection |
| Synthetic supporting data | Supplier and inventory simulation | To be designed |

## 8. Finalization

The selection will be confirmed after the actual downloaded files have been inspected and profiled.

Dataset versions, download dates, source attribution and applicable licenses will be recorded.

---

**End of Data Source Register**