-- =============================================================================
-- BANK CUSTOMER CHURN PREDICTION - ADVANCED ANALYTICAL QUERIES & KPIS
-- Run these queries for business reporting, validation, and insights
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. DECILE ANALYSIS & MODEL LIFT (Validates ML Risk Concentration)
-- Ranks customers into 10 buckets from highest risk to lowest risk.
-- Calculates cumulative capture rate to prove model effectiveness.
-- -----------------------------------------------------------------------------
WITH DecileRanked AS (
    SELECT 
        CustomerID,
        Balance,
        ActualChurn,
        ChurnProbability,
        NTILE(10) OVER (ORDER BY ChurnProbability DESC) AS RiskDecile
    FROM Fact_Churn_Predictions
),
DecileSummary AS (
    SELECT 
        RiskDecile,
        COUNT(*) AS TotalCustomers,
        SUM(ActualChurn) AS ActualChurners,
        ROUND(AVG(ChurnProbability) * 100.0, 2) AS AvgPredictedProbPct,
        ROUND(100.0 * SUM(ActualChurn) / COUNT(*), 2) AS ActualChurnRatePct,
        ROUND(SUM(Balance), 2) AS BalanceInDecile
    FROM DecileRanked
    GROUP BY RiskDecile
)
SELECT 
    RiskDecile,
    TotalCustomers,
    ActualChurners,
    AvgPredictedProbPct,
    ActualChurnRatePct,
    BalanceInDecile,
    -- Lift compared to average baseline churn (20.37%)
    ROUND(ActualChurnRatePct / 20.37, 2) AS LiftVsBaseline,
    -- Cumulative churners
    SUM(ActualChurners) OVER (ORDER BY RiskDecile) AS CumulativeChurners,
    ROUND(100.0 * SUM(ActualChurners) OVER (ORDER BY RiskDecile) / 
          (SELECT SUM(ActualChurn) FROM Fact_Churn_Predictions), 2) AS CumulativeGainPct
FROM DecileSummary
ORDER BY RiskDecile;

-- -----------------------------------------------------------------------------
-- 2. REGIONAL CHURN & REVENUE LOSS SUMMARY
-- Highlights the German market anomaly vs France and Spain
-- -----------------------------------------------------------------------------
SELECT 
    g.CountryName AS Geography,
    COUNT(c.CustomerID) AS TotalCustomers,
    SUM(p.ActualChurn) AS TotalChurners,
    ROUND(100.0 * SUM(p.ActualChurn) / COUNT(c.CustomerID), 2) AS ChurnRatePct,
    ROUND(AVG(f.Balance), 2) AS AvgCustomerBalance,
    ROUND(SUM(CASE WHEN p.ActualChurn = 1 THEN f.Balance ELSE 0 END), 2) AS CapitalLostToChurn,
    ROUND(SUM(CASE WHEN p.ChurnProbability >= 0.50 THEN f.Balance ELSE 0 END), 2) AS CapitalAtRisk,
    ROUND(AVG(p.CustomerLifetimeValue), 2) AS AvgCLV
FROM Dim_Customer c
JOIN Dim_Geography g ON c.GeographyID = g.GeographyID
JOIN Fact_Account_Snapshot f ON c.CustomerID = f.CustomerID
JOIN Fact_Churn_Predictions p ON c.CustomerID = p.CustomerID
GROUP BY g.CountryName
ORDER BY ChurnRatePct DESC;

-- -----------------------------------------------------------------------------
-- 3. PRODUCT PENETRATION & RETENTION MATRIX
-- Evaluates churn risk by number of banking products held
-- -----------------------------------------------------------------------------
SELECT 
    f.NumOfProducts,
    COUNT(c.CustomerID) AS CustomerCount,
    SUM(p.ActualChurn) AS ChurnedCount,
    ROUND(100.0 * SUM(p.ActualChurn) / COUNT(c.CustomerID), 2) AS ChurnRatePct,
    ROUND(AVG(p.ChurnProbability) * 100.0, 2) AS AvgPredictedRiskPct,
    ROUND(SUM(f.Balance), 2) AS TotalBalance,
    ROUND(AVG(f.EstimatedSalary), 2) AS AvgSalary
FROM Dim_Customer c
JOIN Fact_Account_Snapshot f ON c.CustomerID = f.CustomerID
JOIN Fact_Churn_Predictions p ON c.CustomerID = p.CustomerID
GROUP BY f.NumOfProducts
ORDER BY f.NumOfProducts;

-- -----------------------------------------------------------------------------
-- 4. AGE BAND & TENURE COHORT ANALYSIS
-- Analyzes which age groups and tenure milestones leak customer capital
-- -----------------------------------------------------------------------------
SELECT 
    c.AgeBucket,
    COUNT(c.CustomerID) AS TotalCustomers,
    SUM(p.ActualChurn) AS ChurnedCustomers,
    ROUND(100.0 * SUM(p.ActualChurn) / COUNT(c.CustomerID), 2) AS ChurnRatePct,
    ROUND(AVG(c.TenureYears), 1) AS AvgTenure,
    ROUND(SUM(f.Balance), 2) AS TotalDepositBalance,
    ROUND(SUM(p.CustomerLifetimeValue), 2) AS TotalCLV
FROM Dim_Customer c
JOIN Fact_Account_Snapshot f ON c.CustomerID = f.CustomerID
JOIN Fact_Churn_Predictions p ON c.CustomerID = p.CustomerID
GROUP BY c.AgeBucket
ORDER BY ChurnRatePct DESC;

-- -----------------------------------------------------------------------------
-- 5. ACTIVITY STATUS IMPACT (Active vs Inactive Members)
-- Quantifies the financial penalty of dormant/inactive accounts
-- -----------------------------------------------------------------------------
SELECT 
    CASE WHEN f.IsActiveMember = 1 THEN 'Active Member' ELSE 'Inactive Member' END AS MemberStatus,
    COUNT(c.CustomerID) AS CustomerCount,
    SUM(p.ActualChurn) AS ChurnedCount,
    ROUND(100.0 * SUM(p.ActualChurn) / COUNT(c.CustomerID), 2) AS ChurnRatePct,
    ROUND(SUM(f.Balance), 2) AS TotalDeposits,
    ROUND(AVG(p.CustomerLifetimeValue), 2) AS AvgCustomerCLV
FROM Dim_Customer c
JOIN Fact_Account_Snapshot f ON c.CustomerID = f.CustomerID
JOIN Fact_Churn_Predictions p ON c.CustomerID = p.CustomerID
GROUP BY f.IsActiveMember;
