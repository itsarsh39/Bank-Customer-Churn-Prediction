# 📊 Power BI 3-Page Dashboard Design & Visual Blueprint

This guide provides a comprehensive visual layout, configuration settings, visual types, and color schemes for building the 3-page Bank Customer Churn Power BI Dashboard.

---

## 🎨 Theme & Color Palette Guidelines

* **Primary Corporate Navy**: `#1E3A8A` (Header bars, main cards)
* **High Risk / Alert Red**: `#DC2626` (Churners, High Risk Tiers, Capital at Risk)
* **Medium Risk Amber**: `#F59E0B` (Warning zones, 30-50% risk)
* **Low Risk / Retained Green**: `#10B981` (Safe customers, Retained capital)
* **Neutral Background**: `#F8FAFC`

---

## 📄 PAGE 1: Executive C-Suite Overview (Macro Strategic View)

**Target Audience**: Chief Risk Officer (CRO), Head of Retail Banking, C-Suite Executives.
**Goal**: Immediate pulse check on portfolio health, churn velocity, and financial capital at risk.

### Visual Layout Grid:

```text
+--------------------------------------------------------------------------------------------------------+
| 🏦 BANCO GLOBAL - EXECUTIVE CHURN & CAPITAL RETENTION COMMAND CENTER            [Filters: Year, Country]|
+--------------------------------------------------------------------------------------------------------+
| [ CARD 1 ]             | [ CARD 2 ]             | [ CARD 3 ]             | [ CARD 4 ]                  |
| Total Customers        | Actual Churn Rate %    | Capital at Risk ($)    | Model Precision / Recall    |
| 10,000                 | 20.4% (Target: 15.0%)  | $158.4M                | 57.0% / 66.1%               |
+--------------------------------------------------------------------------------------------------------+
| [ VISUAL 1: Map / Bar ]                         | [ VISUAL 2: Stacked Bar Chart ]                      |
| Geographic Churn & Balance Concentration        | Churn Rate by Age Tier & Gender                      |
| Germany (32.4%) vs France (16.2%) vs Spain (16.7%)| Highest Risk: Age 45-60 (Senior Bucket > 50% churn) |
+--------------------------------------------------------------------------------------------------------+
| [ VISUAL 3: Clustered Column Chart ]            | [ VISUAL 4: Donut Chart ]                            |
| Churn by Product Holding Count (1, 2, 3, 4)     | Portfolio Segments (High Value At Risk, Safe, etc.)  |
| 1 Product: 27.7% Churn, 2 Products: 7.6% Churn  | High Value At Risk: 7.1% (Immediate VIP focus)      |
+--------------------------------------------------------------------------------------------------------+
```

### Visual Specifications:
1. **KPI Cards (Top Banner)**:
   * Card 1: `[Total Customers]`
   * Card 2: `[Actual Churn Rate %]` with Conditional Formatting (Red if > 15%).
   * Card 3: `[Portfolio Capital at Risk (Prob >= 50%)]`
   * Card 4: `[Annual Revenue at Risk]`
2. **Filled Map / Shape Map**:
   * Location: `Dim_Geography[CountryName]`
   * Color saturation: `[Actual Churn Rate %]`
   * Tooltip: `[Total Customers]`, `[Capital Lost to Historical Churn]`
3. **Stacked Bar Chart**:
   * Y-Axis: `Dim_Customer[AgeBucket]`
   * X-Axis: `[Actual Churned Customers]`
   * Legend: `Dim_Customer[Gender]`
4. **Column Chart (Product Penetration)**:
   * X-Axis: `Dim_Product[ProductCountLabel]`
   * Y-Axis: `[Actual Churn Rate %]`

---

## 📄 PAGE 2: Explainable AI & Risk Diagnostics (Diagnostic Hub)

**Target Audience**: Lead Data Scientists, Risk Analysts, Campaign Strategy Managers.
**Goal**: Explain **why** customers churn using Machine Learning interpretations (SHAP) and interactive AI visuals.

### Visual Layout Grid:

```text
+--------------------------------------------------------------------------------------------------------+
| 🧠 EXPLAINABLE AI (XAI) & RETENTION WHAT-IF SIMULATOR                                                  |
+--------------------------------------------------------------------------------------------------------+
| [ SLICER / PARAMETER 1 ]                         | [ SLICER / PARAMETER 2 ]                           |
| Churn Risk Threshold Cutoff Slider (0.10 - 0.90) | Target Retention Success Rate (5% - 50%)            |
+--------------------------------------------------------------------------------------------------------+
| [ VISUAL 1: Tornado Bar Chart ]                  | [ VISUAL 2: AI Decomposition Tree ]                 |
| Global SHAP Feature Importance                   | Root-Cause Breakdown of Churn Rate                  |
| 1. Age                                           | Total Portfolio (20.4%)                             |
| 2. NumOfProducts                                 |   ├── Country: Germany (32.4%)                      |
| 3. IsActiveMember                                |   │     └── Products: 1 Product (42.1%)            |
| 4. Balance                                       |   └── Products: >= 3 Products (82.7%)               |
+--------------------------------------------------------------------------------------------------------+
| [ VISUAL 3: Scatter Plot ]                       | [ VISUAL 4: What-If Campaign ROI Matrix ]           |
| Customer Lifetime Value (CLV) vs Churn Prob      | Simulated Flagged Customers: 2,120                  |
| Quadrants: High Value Safe vs High Value At Risk | Estimated Revenue Saved: $340,000                   |
+--------------------------------------------------------------------------------------------------------+
```

### Visual Specifications:
1. **What-If Slider Parameters**:
   * Slicer 1: `ChurnThreshold[ChurnThreshold Value]` (Default 0.50)
   * Slicer 2: `RetentionSuccessRate[RetentionSuccessRate Value]` (Default 20%)
2. **Decomposition Tree (Power BI Native AI Visual)**:
   * Analyze: `[Actual Churn Rate %]`
   * Explain By: `Dim_Geography[CountryName]`, `Dim_Product[ProductCountLabel]`, `Fact_Account_Snapshot[IsActiveMember]`, `Dim_Customer[AgeBucket]`, `Fact_Account_Snapshot[HasZeroBalance]`
3. **Key Influencers Visual (AI Visual)**:
   * Analyze: `Fact_Churn_Predictions[ActualChurn]`
   * Explain By: `Age`, `NumOfProducts`, `Balance`, `IsActiveMember`, `CreditScore`, `CountryName`
4. **Scatter Chart (Segment Quadrants)**:
   * X-Axis: `Fact_Churn_Predictions[ChurnProbability]`
   * Y-Axis: `Fact_Churn_Predictions[CustomerLifetimeValue]`
   * Legend: `Fact_Churn_Predictions[CustomerSegment]`
   * Reference Lines: X = 0.50 (Risk Cutoff), Y = Median CLV

---

## 📄 PAGE 3: Operational Relationship Manager Worklist (Action Center)

**Target Audience**: Branch Managers, Relationship Managers (RMs), Customer Support Specialists.
**Goal**: Direct operational intervention. Who do I call today, what is their risk profile, and what offer should I make?

### Visual Layout Grid:

```text
+--------------------------------------------------------------------------------------------------------+
| 🎯 RETENTION ACTION CENTER - RELATIONSHIP MANAGER WORKLIST                                             |
+--------------------------------------------------------------------------------------------------------+
| [ Slicers: Country, Segment, Risk Tier, Balance Minimum ]                                              |
+--------------------------------------------------------------------------------------------------------+
| [ DRILL-THROUGH WORKLIST TABLE ]                                                                       |
| Cust ID | Surname | Country | Balance | Churn Prob | CLV | Segment | Recommended Retention Playbook|
| 15634602| Hargrave| France  | $125k   | 82.4%      | $14k| HighRisk| VIP High-Yield Savings + RM Call|
| 15619304| Onio    | Germany | $160k   | 78.1%      | $18k| HighRisk| Fee Waiver + Wealth Advisory   |
+--------------------------------------------------------------------------------------------------------+
| [ DRILL-THROUGH CUSTOMER PROFILE CARD ] (Filtered on Click)                                            |
| Name: Hargrave | Age: 42 | Products: 1 | Active: No | Top Risk Factor: Single Product Monoline        |
| Prescribed Action: Immediate Outreach via Priority Relationship Manager Phone Line                    |
+--------------------------------------------------------------------------------------------------------+
```

### Visual Specifications:
1. **Interactive Operational Table**:
   * Columns: `Dim_Customer[CustomerID]`, `Dim_Customer[Surname]`, `Dim_Geography[CountryName]`, `Fact_Account_Snapshot[Balance]`, `Fact_Churn_Predictions[ChurnProbability]`, `Fact_Churn_Predictions[CustomerLifetimeValue]`, `Fact_Churn_Predictions[CustomerSegment]`
   * Conditional Formatting:
     * Data Bars on `ChurnProbability` (Gradient Yellow to Red).
     * Background Color on `CustomerSegment`: Soft Red for `High Value AT RISK`, Soft Green for `High Value Safe`.
2. **Drill-Through Target Page**:
   * Configure this page as a Drill-Through destination based on `Dim_Customer[CustomerID]`.
   * When an RM right-clicks any customer row on Page 1 or 2, they can drill into their 360-degree customer profile.
3. **Power Automate / Export Button**:
   * Add a Power BI "Power Automate" visual button titled **"Export RM Outreach Queue"** or **"Trigger CRM Retention Task"** to connect directly to email/CRM workflows.
