# 🌟 Power BI Star Schema & Data Modeling Architecture

This document defines the dimensional modeling strategy, relationship cardinalities, data types, and Power Query (M) transformation steps for the Bank Customer Churn Analytics solution.

---

## 1. Dimensional Model Overview

```mermaid
erDiagram
    Dim_Geography ||--o{ Dim_Customer : "1 to Many (GeographyID)"
    Dim_Product ||--o{ Fact_Account_Snapshot : "1 to Many (NumOfProducts)"
    Dim_Customer ||--|| Fact_Account_Snapshot : "1 to 1 (CustomerID)"
    Dim_Customer ||--|| Fact_Churn_Predictions : "1 to 1 (CustomerID)"
```

### Table Dictionary & Keys

| Table Name | Table Type | Primary Key | Foreign Keys | Business Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **`Dim_Customer`** | Dimension | `CustomerID` | `GeographyID` | Persistent customer demographic profile, age buckets, credit score tiers. |
| **`Dim_Geography`** | Dimension | `GeographyID` | - | Country reference, ISO codes, regional risk tiers. |
| **`Dim_Product`** | Dimension | `ProductCountID` | - | Product holding depth (1 to 4 products), risk profiles, recommended actions. |
| **`Fact_Account_Snapshot`** | Fact (Financial) | `SnapshotID` | `CustomerID`, `NumOfProducts` | Customer account balances, salaries, engagement scores, and annual revenues. |
| **`Fact_Churn_Predictions`** | Fact (ML Scores) | `PredictionID` | `CustomerID` | ML churn probabilities, binary predictions, CLV, risk tiers, and SHAP top drivers. |

---

## 2. Power BI Relationship Configuration

Configure these relationships in the **Power BI Model View**:

1. **`Dim_Geography` to `Dim_Customer`**:
   * **From Table**: `Dim_Geography` (`GeographyID`)
   * **To Table**: `Dim_Customer` (`GeographyID`)
   * **Cardinality**: `1 to Many (1:*)`
   * **Cross filter direction**: `Single`
   * **Active**: `True`

2. **`Dim_Customer` to `Fact_Account_Snapshot`**:
   * **From Table**: `Dim_Customer` (`CustomerID`)
   * **To Table**: `Fact_Account_Snapshot` (`CustomerID`)
   * **Cardinality**: `1 to 1 (1:1)` or `1 to Many (1:*)`
   * **Cross filter direction**: `Single` (`Dim_Customer` filters `Fact_Account_Snapshot`)
   * **Active**: `True`

3. **`Dim_Customer` to `Fact_Churn_Predictions`**:
   * **From Table**: `Dim_Customer` (`CustomerID`)
   * **To Table**: `Fact_Churn_Predictions` (`CustomerID`)
   * **Cardinality**: `1 to 1 (1:1)` or `1 to Many (1:*)`
   * **Cross filter direction**: `Single` (`Dim_Customer` filters `Fact_Churn_Predictions`)
   * **Active**: `True`

4. **`Dim_Product` to `Fact_Account_Snapshot`**:
   * **From Table**: `Dim_Product` (`ProductCountID`)
   * **To Table**: `Fact_Account_Snapshot` (`NumOfProducts`)
   * **Cardinality**: `1 to Many (1:*)`
   * **Cross filter direction**: `Single`
   * **Active**: `True`

---

## 3. Connecting Power BI to the Data Sources

You have two simple options to load the data into Power BI Desktop:

### Option A: Import from Clean Star Schema CSV Files (Fastest)
1. In Power BI Desktop, click **Get Data** -> **Text/CSV**.
2. Select each of the following files generated in the `data/` folder:
   * `data/dim_customer.csv`
   * `data/dim_geography.csv`
   * `data/dim_product.csv`
   * `data/fact_account_snapshot.csv`
   * `data/fact_churn_predictions.csv`
3. Click **Transform Data** (Power Query) to confirm column types:
   * Currency columns (`Balance`, `EstimatedSalary`, `CustomerLifetimeValue`, `AnnualRevenue`): Change type to **Fixed Decimal Number ($)**.
   * Probability columns (`ChurnProbability`): Change type to **Percentage (%)**.
   * Identifiers (`CustomerID`, `GeographyID`): Change type to **Whole Number**.
4. Click **Close & Apply**.

### Option B: Single-Table Master Flat Import
If you prefer a single consolidated flat table:
1. Click **Get Data** -> **Text/CSV**.
2. Select `customer_churn_export.csv` from the project root directory.
3. This file contains all 10,000 scored customer records with all demographic, financial, and ML prediction columns pre-joined.

---

## 4. Power Query (M Code) Transformation Template

If loading via Power Query, you can create a dedicated `_Measures` table using this M snippet:

```powerquery-m
let
    Source = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("i44FAA==", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [Column1 = _t]),
    #"Removed Columns" = Table.RemoveColumns(Source,{"Column1"})
in
    #"Removed Columns"
```

Then create all measures from `powerbi/dax_measures.dax` inside this `_Measures` table for organized governance.
