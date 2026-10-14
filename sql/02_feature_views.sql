-- =============================================================================
-- BANK CUSTOMER CHURN PREDICTION - FEATURE VIEWS & MODEL TRANSFORMS
-- =============================================================================

DROP VIEW IF EXISTS vw_MasterCustomerAnalytics;
DROP VIEW IF EXISTS vw_MLTrainingFeatures;
DROP VIEW IF EXISTS vw_CustomerRiskSegments;

-- -----------------------------------------------------------------------------
-- 1. VIEW: vw_MasterCustomerAnalytics
-- Consolidated semantic view joining dimensions and facts for reporting
-- -----------------------------------------------------------------------------
CREATE VIEW vw_MasterCustomerAnalytics AS
SELECT 
    c.CustomerID,
    c.Surname,
    c.Gender,
    c.Age,
    c.AgeBucket,
    c.CreditScore,
    c.CreditScoreBucket,
    c.TenureYears,
    c.HasCrCard,
    g.CountryName AS Geography,
    g.RegionalRiskTier,
    f.Balance,
    f.EstimatedSalary,
    f.BalanceSalaryRatio,
    f.HasZeroBalance,
    f.NumOfProducts,
    f.IsActiveMember,
    f.EngagementScore,
    f.AnnualRevenue,
    p.ActualChurn,
    p.ChurnProbability,
    p.PredictedChurn,
    p.RiskTier,
    p.CustomerLifetimeValue AS CLV,
    p.CustomerSegment,
    p.TopSHAPDriver,
    p.ModelVersion
FROM Dim_Customer c
JOIN Dim_Geography g ON c.GeographyID = g.GeographyID
JOIN Fact_Account_Snapshot f ON c.CustomerID = f.CustomerID
LEFT JOIN Fact_Churn_Predictions p ON c.CustomerID = p.CustomerID;

-- -----------------------------------------------------------------------------
-- 2. VIEW: vw_MLTrainingFeatures
-- Replicates Python feature engineering directly in SQL for in-database scoring
-- -----------------------------------------------------------------------------
CREATE VIEW vw_MLTrainingFeatures AS
SELECT 
    c.CustomerID,
    c.CreditScore,
    CASE WHEN c.Gender = 'Male' THEN 1 ELSE 0 END AS GenderEncoded,
    c.Age,
    c.TenureYears AS Tenure,
    f.Balance,
    f.NumOfProducts,
    c.HasCrCard,
    f.IsActiveMember,
    f.EstimatedSalary,
    ROUND(f.Balance / (f.EstimatedSalary + 1.0), 4) AS BalanceSalaryRatio,
    CASE WHEN f.Balance = 0 THEN 1 ELSE 0 END AS HasZeroBalance,
    CASE WHEN f.Balance > 97198.54 AND f.NumOfProducts >= 2 THEN 1 ELSE 0 END AS IsHighValue,
    ROUND(CAST(c.TenureYears AS DECIMAL) / (c.Age + 1.0), 4) AS TenureAgeRatio,
    (f.IsActiveMember + c.HasCrCard + f.NumOfProducts) AS EngagementScore,
    CASE WHEN g.CountryName = 'Germany' THEN 1 ELSE 0 END AS Geography_Germany,
    CASE WHEN g.CountryName = 'Spain' THEN 1 ELSE 0 END AS Geography_Spain,
    CASE WHEN c.CreditScoreBucket = 'Fair' THEN 1 ELSE 0 END AS CreditScoreBucket_Fair,
    CASE WHEN c.CreditScoreBucket = 'Good' THEN 1 ELSE 0 END AS CreditScoreBucket_Good,
    CASE WHEN c.CreditScoreBucket = 'VeryGood' THEN 1 ELSE 0 END AS CreditScoreBucket_VeryGood,
    CASE WHEN c.CreditScoreBucket = 'Excellent' THEN 1 ELSE 0 END AS CreditScoreBucket_Excellent,
    CASE WHEN c.AgeBucket = 'EarlyMid' THEN 1 ELSE 0 END AS AgeBucket_EarlyMid,
    CASE WHEN c.AgeBucket = 'LateMid' THEN 1 ELSE 0 END AS AgeBucket_LateMid,
    CASE WHEN c.AgeBucket = 'Senior' THEN 1 ELSE 0 END AS AgeBucket_Senior,
    CASE WHEN c.AgeBucket = 'PreElderly' THEN 1 ELSE 0 END AS AgeBucket_PreElderly,
    CASE WHEN c.AgeBucket = 'Elderly' THEN 1 ELSE 0 END AS AgeBucket_Elderly,
    p.ActualChurn AS Exited
FROM Dim_Customer c
JOIN Dim_Geography g ON c.GeographyID = g.GeographyID
JOIN Fact_Account_Snapshot f ON c.CustomerID = f.CustomerID
LEFT JOIN Fact_Churn_Predictions p ON c.CustomerID = p.CustomerID;

-- -----------------------------------------------------------------------------
-- 3. VIEW: vw_CustomerRiskSegments
-- Segmentation matrix by CLV threshold and Churn Probability
-- -----------------------------------------------------------------------------
CREATE VIEW vw_CustomerRiskSegments AS
SELECT 
    CustomerID,
    Surname,
    Geography,
    Age,
    Balance,
    CLV,
    ChurnProbability,
    CASE 
        WHEN ChurnProbability >= 0.70 THEN 'Critical Risk (>= 70%)'
        WHEN ChurnProbability >= 0.50 THEN 'High Risk (50-69%)'
        WHEN ChurnProbability >= 0.30 THEN 'Medium Risk (30-49%)'
        ELSE 'Low Risk (< 30%)'
    END AS DetailedRiskBand,
    CustomerSegment,
    CASE 
        WHEN CustomerSegment = 'High Value AT RISK' THEN 'Tier 1 - Immediate VIP Retention Program'
        WHEN CustomerSegment = 'Low Value AT RISK' THEN 'Tier 2 - Automated Digital Re-engagement'
        WHEN CustomerSegment = 'High Value Safe' THEN 'Tier 3 - Cross-Sell & Upsell Candidate'
        ELSE 'Tier 4 - Standard Nurturing'
    END AS RetentionStrategy
FROM vw_MasterCustomerAnalytics;
