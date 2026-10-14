# 🏦 Bank Customer Churn Prediction & Capital Retention BI Suite

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![SQL](https://img.shields.io/badge/SQL-PostgreSQL_%7C_SQLite_%7C_Snowflake-336791.svg)
![Power BI](https://img.shields.io/badge/Power_BI-DAX_%7C_Star_Schema-F2C811.svg)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.0+-orange.svg)
![SHAP](https://img.shields.io/badge/SHAP-Explainable_AI-red.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B.svg)

## 📌 Problem Statement
A large European bank is experiencing a customer churn rate of **~20.4%**. Since acquiring a new customer costs 5–7x more than retaining an existing one, the bank is losing millions of dollars annually in deposited capital.

This project delivers an **end-to-end Enterprise Data Analytics, Machine Learning, SQL Data Warehouse, and Power BI Business Intelligence platform** to:
1. **Model** raw banking customer data in a relational Star Schema data warehouse.
2. **Predict** individual churn probability with a tuned Random Forest / XGBoost model.
3. **Explain** predictions visually using SHAP (Explainable AI).
4. **Segment** customers by Customer Lifetime Value (CLV) to prioritize high-value retention targets.
5. **Serve** insights through an automated SQLite database, SQL analytical views, and an interactive 3-page Power BI dashboard.

---

## 🏗️ End-to-End Enterprise Architecture

```mermaid
flowchart LR
    A["Raw Banking Records<br>(10,000 Customers)"] --> B["SQL Data Warehouse<br>(Star Schema DDL & Views)"]
    B --> C["Python ML Pipeline<br>(Random Forest + SHAP)"]
    C -->|Scores & Segments| D[("SQLite Database<br>data/bank_churn.db")]
    C -->|Dimensional CSVs| E["Power BI Semantic Model<br>(Star Schema)"]
    D --> F["Analytical KPIs & Deciles<br>(SQL Action Queue)"]
    E --> G["Power BI 3-Page Dashboard<br>(Executive, SHAP, RM Worklist)"]
    C --> H["Streamlit Web App<br>(app.py)"]
```

---

## 🛠️ Tech Stack
| Category | Tools | Description |
| :--- | :--- | :--- |
| **Relational Database & SQL** | SQLite, PostgreSQL DDL, ANSI SQL | Star schema data warehouse, analytical views, decile lift analysis, retention action queues |
| **Business Intelligence** | Power BI, DAX, Power Query (M) | 3-page executive reporting suite, 35+ DAX measures, What-If threshold parameters |
| **Data Science & ML** | Scikit-Learn, XGBoost, Pandas, NumPy | Data cleaning, ratio feature engineering, Random Forest classification |
| **Explainable AI (XAI)** | SHAP (TreeExplainer) | Global feature importance and individual prediction attribution |
| **Web Dashboard** | Streamlit, Plotly | Multi-page interactive application for customer scoring and what-if simulation |

---

## 🗄️ SQL Analytics & Data Warehouse Layer

The `sql/` directory provides production-ready relational schemas and analytical scripts:

* **[`01_schema_ddl.sql`](sql/01_schema_ddl.sql)**: Complete DDL for the Star Schema:
  * Dimensions: `Dim_Customer`, `Dim_Geography`, `Dim_Product`.
  * Facts: `Fact_Account_Snapshot`, `Fact_Churn_Predictions`.
* **[`02_feature_views.sql`](sql/02_feature_views.sql)**: SQL-native feature engineering views (`vw_MasterCustomerAnalytics`, `vw_MLTrainingFeatures`, `vw_CustomerRiskSegments`).
* **[`03_analytical_kpis.sql`](sql/03_analytical_kpis.sql)**:
  * **Model Decile Analysis**: NTILE(10) ranking proving that Decile 1 & 2 capture **>71% of all churners**.
  * **Regional Risk Matrix**: Isolating Germany's 32.4% churn rate vs France (16.2%) and Spain (16.7%).
  * **Product Penetration**: Quantifying extreme churn in 1-product customers (27.7%) and over-leveraged 3+ product holders (82.7%).
* **[`04_retention_action_queue.sql`](sql/04_retention_action_queue.sql)**: Operational worklist query prioritizing high-CLV customers with actionable intervention playbooks.
* **[`src/database_manager.py`](src/database_manager.py)**: Automated Python engine that builds, seeds, and queries the local `data/bank_churn.db` SQLite database.

---

## 📊 Power BI Business Intelligence Suite

The `powerbi/` directory includes the complete blueprint and measures to build a multi-page Power BI report:

* **[`dax_measures.dax`](powerbi/dax_measures.dax)**: Over 35 production-ready DAX measures:
  * **Portfolio KPIs**: `[Total Customers]`, `[Actual Churn Rate %]`, `[Active Member Rate %]`.
  * **Capital at Risk**: `[Portfolio Capital at Risk (Prob >= 50%)]`, `[Annual Revenue at Risk]`, `[CLV at Risk]`.
  * **What-If Parameters**: `[Dynamic Flagged Customers]`, `[Dynamic Capital at Risk ($)]` based on adjustable churn threshold sliders (0.10 to 0.90).
  * **Campaign ROI Simulator**: `[Net Campaign ROI ($)]`, `[Gross Saved Annual Revenue ($)]`, `[Retention Campaign ROI %]`.
* **[`star_schema_model.md`](powerbi/star_schema_model.md)**: Relationship cardinalities, foreign key mappings, and Power Query (M) recipes.
* **[`report_templates_guide.md`](powerbi/report_templates_guide.md)**: Visual layout blueprints for:
  1. **Page 1: Executive C-Suite Dashboard** (Macro portfolio KPIs, geographic map, product churn).
  2. **Page 2: Explainable AI & SHAP Diagnostic Hub** (Decomposition tree, Key Influencers, What-If simulator).
  3. **Page 3: Operational Relationship Manager Worklist** (Conditional formatting, customer drill-through).

---

## 🚀 How to Run the Project

### 1. Clone the repository and install dependencies:
```bash
git clone https://github.com/yourusername/bank-customer-churn-prediction.git
cd bank-customer-churn-prediction
pip install -r requirements.txt
```

### 2. Execute the End-to-End Pipeline:
```bash
python src/model_pipeline.py
```
*(This script cleans the data, trains the models, calculates SHAP values, populates `data/bank_churn.db`, exports Power BI star schema CSVs, and executes SQL analytical queries).*

### 3. Query the Database or Rebuild via CLI:
```bash
python src/database_manager.py
```

### 4. Run the Streamlit Dashboard:
```bash
streamlit run app.py
```

### 5. Launch the Power BI Report:
Open Power BI Desktop and follow the step-by-step setup in [`powerbi/README.md`](powerbi/README.md) using either `customer_churn_export.csv` or the dimensional CSVs in `data/`.

---

## 📁 Repository Structure
```text
bank-customer-churn-prediction/
├── data/
│   ├── churn_modelling.csv        # Original Raw Dataset (10,000 customers)
│   ├── churn_cleaned.csv          # Cleaned dataset
│   ├── bank_churn.db              # SQLite Database (Star Schema + Views)
│   ├── dim_customer.csv           # Star Schema: Customer Dimension
│   ├── dim_geography.csv          # Star Schema: Geography Dimension
│   ├── dim_product.csv            # Star Schema: Product Dimension
│   ├── fact_account_snapshot.csv  # Star Schema: Account Snapshot Fact
│   └── fact_churn_predictions.csv # Star Schema: ML Predictions & CLV Fact
├── images/                        # Generated EDA, SHAP, and Evaluation plots
├── models/
│   ├── bank_churn_model.pkl       # Saved Random Forest model
│   ├── scaler.pkl                 # StandardScaler object
│   └── feature_cols.pkl           # Feature mapping
├── notebooks/
│   └── bank_churn_analysis.ipynb  # Interactive data science notebook
├── powerbi/
│   ├── README.md                  # Power BI setup and quickstart guide
│   ├── dax_measures.dax           # 35+ Production-grade DAX measures
│   ├── star_schema_model.md       # Data model relationships & Power Query guide
│   └── report_templates_guide.md  # 3-Page visual layout blueprint
├── sql/
│   ├── 01_schema_ddl.sql          # Star Schema DDL (SQLite / Postgres / Snowflake)
│   ├── 02_feature_views.sql       # In-database feature engineering views
│   ├── 03_analytical_kpis.sql     # Model deciles, lift, and cohort analytics
│   └── 04_retention_action_queue.sql # Operational Relationship Manager worklist
├── src/
│   ├── database_manager.py        # Automated SQLite builder and query runner
│   └── model_pipeline.py          # Core ML training & database sync script
├── app.py                         # Streamlit multi-page dashboard application
├── customer_churn_export.csv      # Full 10,000-customer enriched dataset for Power BI
├── shap_feature_importance.csv    # Exported SHAP values for Power BI visuals
├── requirements.txt               # Dependencies
└── README.md
```

---

## 💡 Key Business Recommendations
1. **Re-Engage Inactive Members:** Inactive members account for the highest churn. Roll out zero-fee introductory investment periods or exclusive engagement rewards.
2. **Focus on the German Market:** Customers in Germany churn at significantly higher rates (32.4%). Investigate local competitor offerings and regional account fees.
3. **Multi-Product Strategy:** Monoline customers with only 1 product have a 27.7% churn rate. Upsell secondary products (credit cards, savings) using bundled fee waivers.
4. **Targeted Support for Senior Customers:** Age strongly correlates with churn up to age 60. Offer dedicated wealth transition advisors to older demographics.
5. **Operational Retention Worklist:** Use `sql/04_retention_action_queue.sql` and Power BI Page 3 to assign relationship managers to the top high-risk, high-CLV accounts.

---
**Author**: [Your Name] | **LinkedIn**: [Link] | **Email**: [Link]
