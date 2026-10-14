-- =============================================================================
-- BANK CUSTOMER CHURN PREDICTION - OPERATIONAL RETENTION ACTION QUEUE
-- Operational view used by Relationship Managers & Customer Success Teams
-- =============================================================================

DROP VIEW IF EXISTS vw_RetentionActionQueue;

CREATE VIEW vw_RetentionActionQueue AS
SELECT 
    c.CustomerID,
    c.Surname,
    g.CountryName AS Geography,
    c.Gender,
    c.Age,
    c.CreditScore,
    f.Balance,
    f.EstimatedSalary,
    f.NumOfProducts,
    f.IsActiveMember,
    p.ChurnProbability,
    p.CustomerLifetimeValue AS CLV,
    p.CustomerSegment,
    -- Priority Ranking: Highest CLV with highest churn probability first
    DENSE_RANK() OVER (
        ORDER BY (p.CustomerLifetimeValue * p.ChurnProbability) DESC
    ) AS InterventionPriorityRank,
    -- Tailored Retention Playbook based on customer attributes
    CASE 
        WHEN p.CustomerSegment = 'High Value AT RISK' AND g.CountryName = 'Germany' 
            THEN 'VIP Retention: Dedicated German Account Manager & Fee Rebate Review'
        WHEN p.CustomerSegment = 'High Value AT RISK' AND f.NumOfProducts = 1 
            THEN 'VIP Cross-Sell: Offer High-Yield Savings Account / Wealth Advisory'
        WHEN p.CustomerSegment = 'High Value AT RISK' AND f.IsActiveMember = 0 
            THEN 'Engagement Outreach: Zero-Fee Trading Promotion & App Onboarding Call'
        WHEN p.CustomerSegment = 'High Value AT RISK' 
            THEN 'Priority Call: Schedule Annual Financial Health Check with Branch Manager'
        WHEN p.CustomerSegment = 'Low Value AT RISK' AND f.IsActiveMember = 0 
            THEN 'Automated Email: Re-activation Voucher & Digital Banking Perks'
        ELSE 'Digital Channel: Monthly Newsletter & Standard Card Offers'
    END AS PrescribedActionPlaybook,
    -- Estimated potential salvage revenue if customer is retained for 1 year
    ROUND(f.EstimatedSalary * 0.02, 2) AS AnnualRevenueSalvaged
FROM Dim_Customer c
JOIN Dim_Geography g ON c.GeographyID = g.GeographyID
JOIN Fact_Account_Snapshot f ON c.CustomerID = f.CustomerID
JOIN Fact_Churn_Predictions p ON c.CustomerID = p.CustomerID
WHERE p.ChurnProbability >= 0.50
ORDER BY InterventionPriorityRank ASC;

-- Sample query to retrieve Top 25 Highest Priority Customers for today's outreach
-- SELECT * FROM vw_RetentionActionQueue LIMIT 25;
