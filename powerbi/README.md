# 🏦 Power BI Business Intelligence Suite

This folder contains all artifacts required to build, configure, and maintain the enterprise **Bank Customer Churn & Capital Retention Power BI Report**.

---

## 📁 Power BI Asset Directory Structure

* **`dax_measures.dax`**: Complete production DAX library containing 35+ formulas (Portfolio KPIs, Churn Rates, Capital at Risk, What-If Parameters, Campaign ROI).
* **`star_schema_model.md`**: Dimensional modeling architecture, primary/foreign keys, cardinality settings, and Power Query (M) scripts.
* **`report_templates_guide.md`**: Complete layout design and visual specifications for the 3-page reporting suite (Executive Summary, Explainable AI / SHAP Hub, Operational RM Worklist).

---

## 🚀 Quickstart: Building the Report in Power BI Desktop

### Step 1: Ingest Data
1. Open **Power BI Desktop**.
2. Click **Get Data** -> **Text/CSV**.
3. Choose either:
   * **Multi-Table Star Schema (Recommended)**: Import the 5 tables from `data/`:
     * `data/dim_customer.csv`
     * `data/dim_geography.csv`
     * `data/dim_product.csv`
     * `data/fact_account_snapshot.csv`
     * `data/fact_churn_predictions.csv`
   * **Single Master Flat File**: Import `customer_churn_export.csv` from the root directory.

### Step 2: Establish Relationships (Model View)
Follow the diagram in [`star_schema_model.md`](star_schema_model.md):
* Link `Dim_Customer[CustomerID]` to `Fact_Account_Snapshot[CustomerID]` (1 to 1).
* Link `Dim_Customer[CustomerID]` to `Fact_Churn_Predictions[CustomerID]` (1 to 1).
* Link `Dim_Geography[GeographyID]` to `Dim_Customer[GeographyID]` (1 to Many).
* Link `Dim_Product[ProductCountID]` to `Fact_Account_Snapshot[NumOfProducts]` (1 to Many).

### Step 3: Add DAX Measures
1. Create a table named `_Measures` in Power BI.
2. Copy and paste the measures from [`dax_measures.dax`](dax_measures.dax).

### Step 4: Build the 3 Report Pages
Follow the visual blueprints in [`report_templates_guide.md`](report_templates_guide.md):
* **Page 1**: Executive C-Suite Dashboard (Macro portfolio health, geographic breakdown, product churn).
* **Page 2**: Explainable AI & SHAP Diagnostic Hub (Decomposition tree, Key Influencers, What-If retention simulator).
* **Page 3**: Operational Relationship Manager Worklist (Customer table with conditional formatting, drill-through 360 profile).
