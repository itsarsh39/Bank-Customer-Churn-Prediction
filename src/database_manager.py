import sqlite3
import pandas as pd
import numpy as np
import os
import sys

DB_PATH = os.path.join('data', 'bank_churn.db')
RAW_DATA_PATH = os.path.join('data', 'churn_modelling.csv')

def get_connection():
    """Create and return a database connection to SQLite."""
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def execute_sql_file(conn, file_path):
    """Executes a multi-statement SQL script file."""
    if not os.path.exists(file_path):
        print(f"Warning: SQL file {file_path} not found.")
        return
    with open(file_path, 'r', encoding='utf-8') as f:
        sql_script = f.read()
    conn.executescript(sql_script)
    conn.commit()

def initialize_database():
    """Builds the database tables and reference dimensions."""
    print(f"Initializing SQLite database at: {DB_PATH}")
    conn = get_connection()
    
    # 1. Execute DDL
    conn.execute("PRAGMA foreign_keys = OFF;")
    ddl_path = os.path.join('sql', '01_schema_ddl.sql')
    execute_sql_file(conn, ddl_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    
    # 2. Populate Dim_Geography
    geography_data = [
        (1, 'France', 'FRA', 'EUR', 'Low'),
        (2, 'Germany', 'DEU', 'EUR', 'High'),
        (3, 'Spain', 'ESP', 'EUR', 'Medium')
    ]
    conn.executemany("""
        INSERT OR REPLACE INTO Dim_Geography (GeographyID, CountryName, CountryCode, CurrencyCode, RegionalRiskTier)
        VALUES (?, ?, ?, ?, ?);
    """, geography_data)
    
    # 3. Populate Dim_Product
    product_data = [
        (1, '1 Product (Monoline)', 'Extremely High Risk', 'Immediate Cross-Sell Campaign (Credit Card / Savings)'),
        (2, '2 Products (Dual Service)', 'Low Risk / Optimal', 'Relationship Maintenance & Loyalty Rewards'),
        (3, '3 Products (Multi-Account)', 'High Risk / Complexity', 'Account Rationalization & Service Review'),
        (4, '4 Products (Over-Leveraged)', 'Critical Risk / Dissatisfaction', 'High-Touch Account Intervention')
    ]
    conn.executemany("""
        INSERT OR REPLACE INTO Dim_Product (ProductCountID, ProductCountLabel, RiskProfile, RecommendedAction)
        VALUES (?, ?, ?, ?);
    """, product_data)
    
    conn.commit()
    conn.close()
    print("Database schema and dimension reference tables initialized successfully.")

def populate_core_tables():
    """Loads raw data, performs feature engineering, and populates Dim_Customer & Fact_Account_Snapshot."""
    if not os.path.exists(RAW_DATA_PATH):
        raise FileNotFoundError(f"Raw data file not found at {RAW_DATA_PATH}")
        
    print(f"Reading raw banking data from {RAW_DATA_PATH}...")
    df = pd.read_csv(RAW_DATA_PATH)
    
    # Geography mapping
    geo_map = {'France': 1, 'Germany': 2, 'Spain': 3}
    df['GeographyID'] = df['Geography'].map(geo_map)
    
    # Age bucket
    df['AgeBucket'] = pd.cut(
        df['Age'], 
        bins=[0, 25, 35, 45, 55, 65, 120], 
        labels=['Young', 'EarlyMid', 'LateMid', 'Senior', 'PreElderly', 'Elderly']
    ).astype(str)
    
    # CreditScore bucket
    df['CreditScoreBucket'] = pd.cut(
        df['CreditScore'], 
        bins=[0, 580, 670, 740, 800, 900], 
        labels=['Poor', 'Fair', 'Good', 'VeryGood', 'Excellent']
    ).astype(str)
    
    # Connect
    conn = get_connection()
    cursor = conn.cursor()
    
    # Insert into Dim_Customer
    print("Populating Dim_Customer table...")
    customers = df[[
        'CustomerId', 'Surname', 'Gender', 'Age', 'AgeBucket', 
        'CreditScore', 'CreditScoreBucket', 'Tenure', 'GeographyID', 'HasCrCard'
    ]].drop_duplicates(subset=['CustomerId'])
    
    cursor.executemany("""
        INSERT OR REPLACE INTO Dim_Customer (
            CustomerID, Surname, Gender, Age, AgeBucket, 
            CreditScore, CreditScoreBucket, TenureYears, GeographyID, HasCrCard
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, customers.values.tolist())
    
    # Insert into Fact_Account_Snapshot
    print("Populating Fact_Account_Snapshot table...")
    df['BalanceSalaryRatio'] = (df['Balance'] / (df['EstimatedSalary'] + 1.0)).round(4)
    df['HasZeroBalance'] = (df['Balance'] == 0).astype(int)
    df['EngagementScore'] = df['IsActiveMember'] + df['HasCrCard'] + df['NumOfProducts']
    df['AnnualRevenue'] = (df['EstimatedSalary'] * 0.02).round(2)
    
    snapshots = []
    for idx, row in df.iterrows():
        snapshots.append((
            int(idx + 1),
            int(row['CustomerId']),
            float(row['Balance']),
            float(row['EstimatedSalary']),
            float(row['BalanceSalaryRatio']),
            int(row['HasZeroBalance']),
            int(row['NumOfProducts']),
            int(row['IsActiveMember']),
            int(row['EngagementScore']),
            float(row['AnnualRevenue'])
        ))
        
    cursor.executemany("""
        INSERT OR REPLACE INTO Fact_Account_Snapshot (
            SnapshotID, CustomerID, Balance, EstimatedSalary, BalanceSalaryRatio,
            HasZeroBalance, NumOfProducts, IsActiveMember, EngagementScore, AnnualRevenue
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, snapshots)
    
    conn.commit()
    
    # Execute Views
    print("Creating analytical and feature views in SQLite...")
    execute_sql_file(conn, os.path.join('sql', '02_feature_views.sql'))
    execute_sql_file(conn, os.path.join('sql', '04_retention_action_queue.sql'))
    
    conn.close()
    print(f"Successfully populated {len(customers)} customers and {len(snapshots)} account snapshots.")

def sync_predictions(predictions_df):
    """
    Populates Fact_Churn_Predictions with model inferences.
    predictions_df must contain:
    [CustomerId, ActualChurn, ChurnProbability, PredictedChurn, RiskTier, CLV, CustomerSegment, TopSHAPDriver]
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    print(f"Syncing {len(predictions_df)} ML model predictions into Fact_Churn_Predictions...")
    
    records = []
    for idx, row in predictions_df.iterrows():
        records.append((
            int(idx + 1),
            int(row['CustomerId']),
            int(row['ActualChurn']),
            float(row['ChurnProbability']),
            int(row['PredictedChurn']),
            str(row['RiskTier']),
            float(row['CLV']),
            str(row['CustomerSegment']),
            str(row.get('TopSHAPDriver', 'General Risk Profile')),
            'RandomForest_v1.0'
        ))
        
    cursor.executemany("""
        INSERT OR REPLACE INTO Fact_Churn_Predictions (
            PredictionID, CustomerID, ActualChurn, ChurnProbability,
            PredictedChurn, RiskTier, CustomerLifetimeValue, CustomerSegment,
            TopSHAPDriver, ModelVersion
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, records)
    
    conn.commit()
    conn.close()
    print("Model predictions successfully committed to database.")

def run_query(query_str):
    """Executes a query and returns a pandas DataFrame."""
    conn = get_connection()
    df = pd.read_sql_query(query_str, conn)
    conn.close()
    return df

def main():
    initialize_database()
    populate_core_tables()
    print("\nDatabase build complete! Ready for analytics and model predictions.")

if __name__ == '__main__':
    main()
