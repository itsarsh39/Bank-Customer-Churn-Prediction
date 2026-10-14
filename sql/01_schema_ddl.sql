-- =============================================================================
-- BANK CUSTOMER CHURN PREDICTION - STAR SCHEMA DDL
-- Compatible with: SQLite, PostgreSQL, MySQL, Snowflake, SQL Server
-- =============================================================================

-- Temporarily disable foreign keys during drops to prevent order conflicts
PRAGMA foreign_keys = OFF;

-- Drop existing tables in reverse dependency order
DROP TABLE IF EXISTS Fact_Churn_Predictions;
DROP TABLE IF EXISTS Fact_Account_Snapshot;
DROP TABLE IF EXISTS Dim_Customer;
DROP TABLE IF EXISTS Dim_Product;
DROP TABLE IF EXISTS Dim_Geography;

PRAGMA foreign_keys = ON;

-- -----------------------------------------------------------------------------
-- 1. DIMENSION: Dim_Geography
-- Stores regional demographic metadata and risk classification
-- -----------------------------------------------------------------------------
CREATE TABLE Dim_Geography (
    GeographyID INTEGER PRIMARY KEY,
    CountryName VARCHAR(50) NOT NULL UNIQUE,
    CountryCode CHAR(3) NOT NULL,
    CurrencyCode CHAR(3) DEFAULT 'EUR',
    RegionalRiskTier VARCHAR(20) DEFAULT 'Standard'
);

-- -----------------------------------------------------------------------------
-- 2. DIMENSION: Dim_Customer
-- Stores persistent customer attributes and demographic profiles
-- -----------------------------------------------------------------------------
CREATE TABLE Dim_Customer (
    CustomerID INTEGER PRIMARY KEY,
    Surname VARCHAR(100) NOT NULL,
    Gender VARCHAR(10) NOT NULL,
    Age INTEGER NOT NULL,
    AgeBucket VARCHAR(20) NOT NULL,
    CreditScore INTEGER NOT NULL,
    CreditScoreBucket VARCHAR(20) NOT NULL,
    TenureYears INTEGER NOT NULL,
    GeographyID INTEGER NOT NULL,
    HasCrCard INTEGER NOT NULL CHECK (HasCrCard IN (0, 1)),
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (GeographyID) REFERENCES Dim_Geography(GeographyID)
);

-- -----------------------------------------------------------------------------
-- 3. DIMENSION: Dim_Product
-- Reference table for banking product categories held by customers
-- -----------------------------------------------------------------------------
CREATE TABLE Dim_Product (
    ProductCountID INTEGER PRIMARY KEY,
    ProductCountLabel VARCHAR(50) NOT NULL,
    RiskProfile VARCHAR(50) NOT NULL,
    RecommendedAction VARCHAR(100) NOT NULL
);

-- -----------------------------------------------------------------------------
-- 4. FACT: Fact_Account_Snapshot
-- Financial balances, salary estimates, and active status snapshots
-- -----------------------------------------------------------------------------
CREATE TABLE Fact_Account_Snapshot (
    SnapshotID INTEGER PRIMARY KEY,
    CustomerID INTEGER NOT NULL,
    Balance DECIMAL(15, 2) NOT NULL,
    EstimatedSalary DECIMAL(15, 2) NOT NULL,
    BalanceSalaryRatio DECIMAL(10, 4) NOT NULL,
    HasZeroBalance INTEGER NOT NULL CHECK (HasZeroBalance IN (0, 1)),
    NumOfProducts INTEGER NOT NULL,
    IsActiveMember INTEGER NOT NULL CHECK (IsActiveMember IN (0, 1)),
    EngagementScore INTEGER NOT NULL,
    AnnualRevenue DECIMAL(15, 2) NOT NULL,
    SnapshotDate DATE DEFAULT CURRENT_DATE,
    FOREIGN KEY (CustomerID) REFERENCES Dim_Customer(CustomerID)
);

-- -----------------------------------------------------------------------------
-- 5. FACT: Fact_Churn_Predictions
-- Machine Learning model scores, churn probability, CLV, and risk tier
-- -----------------------------------------------------------------------------
CREATE TABLE Fact_Churn_Predictions (
    PredictionID INTEGER PRIMARY KEY,
    CustomerID INTEGER NOT NULL UNIQUE,
    ActualChurn INTEGER NOT NULL CHECK (ActualChurn IN (0, 1)),
    ChurnProbability DECIMAL(6, 4) NOT NULL,
    PredictedChurn INTEGER NOT NULL CHECK (PredictedChurn IN (0, 1)),
    RiskTier VARCHAR(20) NOT NULL,
    CustomerLifetimeValue DECIMAL(15, 2) NOT NULL,
    CustomerSegment VARCHAR(50) NOT NULL,
    TopSHAPDriver VARCHAR(100),
    ModelVersion VARCHAR(50) DEFAULT 'RandomForest_v1.0',
    PredictionDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (CustomerID) REFERENCES Dim_Customer(CustomerID)
);

-- -----------------------------------------------------------------------------
-- INDEXES FOR QUERY OPTIMIZATION & FAST REPORTING
-- -----------------------------------------------------------------------------
CREATE INDEX idx_customer_geography ON Dim_Customer(GeographyID);
CREATE INDEX idx_customer_age_credit ON Dim_Customer(AgeBucket, CreditScoreBucket);
CREATE INDEX idx_snapshot_customer ON Fact_Account_Snapshot(CustomerID);
CREATE INDEX idx_snapshot_active_products ON Fact_Account_Snapshot(IsActiveMember, NumOfProducts);
CREATE INDEX idx_prediction_prob ON Fact_Churn_Predictions(ChurnProbability);
CREATE INDEX idx_prediction_segment ON Fact_Churn_Predictions(CustomerSegment);
