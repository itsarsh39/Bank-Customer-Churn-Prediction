import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import joblib

from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.metrics import confusion_matrix, roc_curve

# If xgboost/shap are not installed, the script will gracefully handle or fail depending on user environment
try:
    import xgboost as xgb
except ImportError:
    print("XGBoost not installed. Please pip install xgboost")

try:
    import shap
except ImportError:
    print("SHAP not installed. Please pip install shap")

import os
import sys

# Ensure project root is in path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import src.database_manager as dbm

# Create directories
os.makedirs('data', exist_ok=True)
os.makedirs('images', exist_ok=True)
os.makedirs('models', exist_ok=True)

def main():
    print("="*50)
    print("BANK CUSTOMER CHURN PREDICTION PIPELINE")
    print("="*50)

    # ---------------------------------------------------------
    # PROMPT 1 & 2: Load & Clean Data
    # ---------------------------------------------------------
    print("\n--- PHASE 1: Loading & Cleaning Data ---")
    df = pd.read_csv('data/churn_modelling.csv')
    df_raw = df.copy()
    
    # Cleaning
    # Drop irrelevant columns: RowNumber, CustomerId, Surname
    cols_to_drop = ['RowNumber', 'CustomerId', 'Surname']
    df_clean = df.drop(columns=[col for col in cols_to_drop if col in df.columns])
    
    # Remove duplicates
    df_clean = df_clean.drop_duplicates()
    
    print(f"Data Shape after cleaning: {df_clean.shape}")
    churn_rate = df_clean['Exited'].mean() * 100
    print(f"Overall Churn Rate: {churn_rate:.2f}%")
    
    # Save cleaned
    df_clean.to_csv('data/churn_cleaned.csv', index=False)
    
    # ---------------------------------------------------------
    # PROMPT 3 & 4: EDA (Exporting plots)
    # ---------------------------------------------------------
    print("\n--- PHASE 2: Exploratory Data Analysis ---")
    print("Generating EDA visualization plots and saving to images/ folder...")
    sns.set_theme(style="whitegrid")
    
    # 1. Churn Distribution
    plt.figure(figsize=(6,4))
    sns.countplot(data=df_clean, x='Exited', hue='Exited', palette=['green', 'red'], legend=False)
    plt.title('Overall Churn Distribution')
    plt.savefig('images/01_churn_distribution.png')
    plt.close()
    
    # 2. Correlation
    plt.figure(figsize=(10,8))
    numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
    sns.heatmap(df_clean[numeric_cols].corr(), annot=True, fmt=".2f", cmap='coolwarm')
    plt.title('Correlation Heatmap')
    plt.savefig('images/02_correlation_heatmap.png')
    plt.close()

    # 3. Churn by Geography
    plt.figure(figsize=(8,5))
    sns.barplot(data=df_clean, x='Geography', y='Exited', errorbar=None)
    plt.title('Churn Rate by Geography')
    plt.ylabel('Churn Rate')
    plt.savefig('images/03_churn_by_geography.png')
    plt.close()
    
    # 4. Churn by Age
    plt.figure(figsize=(8,5))
    sns.histplot(data=df_clean, x='Age', hue='Exited', multiple="stack", palette=['green', 'red'])
    plt.title('Age Distribution by Churn Status')
    plt.savefig('images/04_age_distribution.png')
    plt.close()

    # ---------------------------------------------------------
    # PROMPT 5: Feature Engineering
    # ---------------------------------------------------------
    print("\n--- PHASE 3: Feature Engineering ---")
    print("Creating new engagement and financial ratio features...")
    # 1. BalanceSalaryRatio
    df_clean['BalanceSalaryRatio'] = df_clean['Balance'] / (df_clean['EstimatedSalary'] + 1)
    
    # 2. CreditScoreBucket
    df_clean['CreditScoreBucket'] = pd.cut(df_clean['CreditScore'], 
                                           bins=[0, 580, 670, 740, 800, 900], 
                                           labels=['Poor', 'Fair', 'Good', 'VeryGood', 'Excellent'])
    
    # 3. AgeBucket
    df_clean['AgeBucket'] = pd.cut(df_clean['Age'], 
                                   bins=[0, 25, 35, 45, 55, 65, 100], 
                                   labels=['Young', 'EarlyMid', 'LateMid', 'Senior', 'PreElderly', 'Elderly'])
    
    # 4. HasZeroBalance
    df_clean['HasZeroBalance'] = (df_clean['Balance'] == 0).astype(int)
    
    # 5. IsHighValue
    median_bal = df_clean['Balance'].median()
    df_clean['IsHighValue'] = ((df_clean['Balance'] > median_bal) & (df_clean['NumOfProducts'] >= 2)).astype(int)
    
    # 6. TenureAgeRatio
    df_clean['TenureAgeRatio'] = df_clean['Tenure'] / (df_clean['Age'] + 1)
    
    # 7. EngagementScore
    df_clean['EngagementScore'] = df_clean['IsActiveMember'] + df_clean['HasCrCard'] + df_clean['NumOfProducts']

    # ---------------------------------------------------------
    # PROMPT 6: Data Preparation
    # ---------------------------------------------------------
    print("\n--- PHASE 4: Data Preparation ---")
    df_prep = df_clean.copy()
    
    # Encode Gender
    le = LabelEncoder()
    df_prep['Gender'] = le.fit_transform(df_prep['Gender']) # Female=0, Male=1
    
    # Dummies
    df_prep = pd.get_dummies(df_prep, columns=['Geography', 'CreditScoreBucket', 'AgeBucket'], drop_first=True)
    
    X = df_prep.drop('Exited', axis=1)
    y = df_prep['Exited']
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Scale
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    X_train_scaled = pd.DataFrame(X_train_scaled, columns=X_train.columns)
    X_test_scaled = pd.DataFrame(X_test_scaled, columns=X_test.columns)
    
    print(f"X_train shape: {X_train.shape}, y_train shape: {y_train.shape}")
    
    # ---------------------------------------------------------
    # PROMPT 7 & 8: Model Building & Comparison
    # ---------------------------------------------------------
    print("\n--- PHASE 5: Model Building & Evaluation ---")
    
    models = {
        'Logistic Regression': LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=200, max_depth=10, min_samples_split=10, class_weight='balanced', random_state=42),
    }
    
    try:
        models['XGBoost'] = xgb.XGBClassifier(n_estimators=200, max_depth=5, learning_rate=0.1, 
                                              scale_pos_weight=(len(y_train)-sum(y_train))/sum(y_train), 
                                              random_state=42)
    except:
        pass
        
    results = {}
    
    plt.figure(figsize=(10, 8))
    
    for name, model in models.items():
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        y_prob = model.predict_proba(X_test_scaled)[:, 1]
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_prob)
        
        results[name] = {'Accuracy': acc, 'Precision': prec, 'Recall': rec, 'F1': f1, 'AUC': auc}
        
        # ROC Curve
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        plt.plot(fpr, tpr, label=f'{name} (AUC = {auc:.3f})')
        
    plt.plot([0, 1], [0, 1], 'k--')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curves')
    plt.legend()
    plt.savefig('images/05_roc_curves.png')
    plt.close()
    
    # Print comparison
    res_df = pd.DataFrame(results).T
    print("\nModel Comparison Table:")
    print(res_df.round(4))
    
    # Choose optimal model (Random Forest is often balanced and interpretable with SHAP)
    best_model = models['Random Forest']
    
    # ---------------------------------------------------------
    # PROMPT 9: Feature Importance
    # ---------------------------------------------------------
    print("\n--- PHASE 6: Feature Importance ---")
    print("Extracting feature importances from Random Forest model...")
    importances = best_model.feature_importances_
    indices = np.argsort(importances)[::-1][:15]
    
    plt.figure(figsize=(10,6))
    plt.title("Top 15 Feature Importances (Random Forest)")
    plt.barh(range(15), importances[indices][::-1], color='b', align='center')
    plt.yticks(range(15), [X_train.columns[i] for i in indices][::-1])
    plt.xlabel('Relative Importance')
    plt.tight_layout()
    plt.savefig('images/06_feature_importance.png')
    plt.close()

    # ---------------------------------------------------------
    # PROMPT 10: SHAP
    # ---------------------------------------------------------
    try:
        print("\n--- PHASE 7: SHAP Explainability ---")
        print("Calculating SHAP values for model interpretation (this may take a moment)...")
        explainer = shap.TreeExplainer(best_model)
        
        # Use a sample for speed
        X_sample = X_test_scaled.sample(500, random_state=42)
        shap_values = explainer.shap_values(X_sample)
        
        # Determine the correct shape for positive class based on SHAP version
        if isinstance(shap_values, list):
            sv = shap_values[1]
        elif len(np.array(shap_values).shape) == 3:
            sv = np.array(shap_values)[:, :, 1]
        else:
            sv = shap_values
            
        shap.summary_plot(sv, X_sample, show=False)
        plt.savefig('images/07_shap_summary.png', bbox_inches='tight')
        plt.close()
    except Exception as e:
        print(f"SHAP Error: {e}")

    # ---------------------------------------------------------
    # PROMPT 11: CLV Analysis
    # ---------------------------------------------------------
    print("\n--- PHASE 8: CLV Analytics ---")
    rf_probs = best_model.predict_proba(X_test_scaled)[:, 1]
    df_test_res = pd.DataFrame({'EstimatedSalary': X_test['EstimatedSalary'].values, 'ChurnProb': rf_probs, 'Actual': y_test.values})
    
    df_test_res['AnnualRevenue'] = df_test_res['EstimatedSalary'] * 0.02
    df_test_res['ExpectedLifetime'] = 5 * (1 - df_test_res['ChurnProb'])
    df_test_res['CLV'] = df_test_res['AnnualRevenue'] * df_test_res['ExpectedLifetime']
    
    median_clv = df_test_res['CLV'].median()
    df_test_res['Segment'] = 'Low Risk'
    df_test_res.loc[(df_test_res['CLV'] > median_clv) & (df_test_res['ChurnProb'] > 0.5), 'Segment'] = 'High Value AT RISK'
    df_test_res.loc[(df_test_res['CLV'] <= median_clv) & (df_test_res['ChurnProb'] > 0.5), 'Segment'] = 'Low Value AT RISK'
    df_test_res.loc[(df_test_res['CLV'] > median_clv) & (df_test_res['ChurnProb'] <= 0.5), 'Segment'] = 'High Value Safe'
    
    print("\nCustomer Segments counts in Test Set:")
    print(df_test_res['Segment'].value_counts())
    
    plt.figure(figsize=(10,6))
    sns.scatterplot(data=df_test_res, x='ChurnProb', y='CLV', hue='Segment')
    plt.axvline(x=0.5, color='r', linestyle='--')
    plt.axhline(y=median_clv, color='k', linestyle='--')
    plt.title("CLV vs Churn Probability Segmentation")
    plt.savefig('images/08_clv_segments.png')
    plt.close()

    # ---------------------------------------------------------
    # PROMPT 12 & 13: Power BI & SQL Database Sync
    # ---------------------------------------------------------
    print("\n--- PHASE 9: Scoring Full Customer Base & Power BI/SQL Sync ---")
    feature_cols = X_train.columns.tolist()

    # Scale the full dataset X
    X_full_scaled = scaler.transform(X)
    X_full_scaled_df = pd.DataFrame(X_full_scaled, columns=feature_cols)

    rf_probs_full = best_model.predict_proba(X_full_scaled_df)[:, 1]
    rf_preds_full = best_model.predict(X_full_scaled_df)

    # 1. Enriched Full Export for Power BI
    df_export = df_raw.copy().reset_index(drop=True)
    df_export['ChurnProb'] = np.round(rf_probs_full, 4)
    df_export['ChurnPred'] = rf_preds_full
    df_export['Actual'] = df_export['Exited']

    df_export['AnnualRevenue'] = np.round(df_export['EstimatedSalary'] * 0.02, 2)
    df_export['ExpectedLifetime'] = np.round(5 * (1 - df_export['ChurnProb']), 2)
    df_export['CLV'] = np.round(df_export['AnnualRevenue'] * df_export['ExpectedLifetime'], 2)

    # Risk Tiers
    df_export['RiskTier'] = 'Low Risk'
    df_export.loc[df_export['ChurnProb'] >= 0.30, 'RiskTier'] = 'Medium Risk'
    df_export.loc[df_export['ChurnProb'] >= 0.50, 'RiskTier'] = 'High Risk'
    df_export.loc[df_export['ChurnProb'] >= 0.70, 'RiskTier'] = 'Critical Risk'

    median_clv = df_export['CLV'].median()
    df_export['Segment'] = 'Low Risk'
    df_export.loc[(df_export['CLV'] > median_clv) & (df_export['ChurnProb'] > 0.5), 'Segment'] = 'High Value AT RISK'
    df_export.loc[(df_export['CLV'] <= median_clv) & (df_export['ChurnProb'] > 0.5), 'Segment'] = 'Low Value AT RISK'
    df_export.loc[(df_export['CLV'] > median_clv) & (df_export['ChurnProb'] <= 0.5), 'Segment'] = 'High Value Safe'

    df_export['GeographyLabel'] = df_export['Geography']
    df_export.insert(0, 'RowID', range(1, len(df_export) + 1))
    df_export.to_csv('customer_churn_export.csv', index=False)
    print(f"Exported customer_churn_export.csv: {df_export.shape} (Full 10,000 customers)")

    # 2. SHAP Explainability Export
    try:
        explainer_pbi = shap.TreeExplainer(best_model)
        X_sample_pbi = X_test_scaled.sample(500, random_state=42)
        shap_values_pbi = explainer_pbi.shap_values(X_sample_pbi)

        if isinstance(shap_values_pbi, list):
            sv_pbi = shap_values_pbi[1]
        elif len(np.array(shap_values_pbi).shape) == 3:
            sv_pbi = np.array(shap_values_pbi)[:, :, 1]
        else:
            sv_pbi = shap_values_pbi

        mean_abs_shap = np.abs(sv_pbi).mean(axis=0)
        shap_summary = pd.DataFrame({
            'Feature': feature_cols,
            'MeanAbsSHAP': mean_abs_shap
        }).sort_values('MeanAbsSHAP', ascending=False)
        shap_summary.to_csv('shap_feature_importance.csv', index=False)
        print(f"Exported shap_feature_importance.csv: {shap_summary.shape}")
        top_feature = shap_summary.iloc[0]['Feature']
    except Exception as e:
        print(f"SHAP Export Warning: {e}")
        top_feature = 'AgeBucket'

    # 3. Database Initialization & Sync
    print("\n--- PHASE 10: Syncing Relational Database (data/bank_churn.db) ---")
    dbm.initialize_database()
    dbm.populate_core_tables()

    predictions_sync_df = pd.DataFrame({
        'CustomerId': df_export['CustomerId'],
        'ActualChurn': df_export['Actual'],
        'ChurnProbability': df_export['ChurnProb'],
        'PredictedChurn': df_export['ChurnPred'],
        'RiskTier': df_export['RiskTier'],
        'CLV': df_export['CLV'],
        'CustomerSegment': df_export['Segment'],
        'TopSHAPDriver': top_feature
    })
    dbm.sync_predictions(predictions_sync_df)

    # 4. Export Star Schema Dimensional CSVs for Power BI
    conn = dbm.get_connection()
    pd.read_sql_query("SELECT * FROM Dim_Customer;", conn).to_csv('data/dim_customer.csv', index=False)
    pd.read_sql_query("SELECT * FROM Dim_Geography;", conn).to_csv('data/dim_geography.csv', index=False)
    pd.read_sql_query("SELECT * FROM Dim_Product;", conn).to_csv('data/dim_product.csv', index=False)
    pd.read_sql_query("SELECT * FROM Fact_Account_Snapshot;", conn).to_csv('data/fact_account_snapshot.csv', index=False)
    pd.read_sql_query("SELECT * FROM Fact_Churn_Predictions;", conn).to_csv('data/fact_churn_predictions.csv', index=False)

    print("\nExecuting sample SQL analytical KPI query (Model Decile Analysis from SQLite):")
    decile_query = """
    WITH Deciles AS (
        SELECT 
            ActualChurn, 
            ChurnProbability, 
            CustomerLifetimeValue,
            NTILE(10) OVER (ORDER BY ChurnProbability DESC) AS RiskDecile
        FROM Fact_Churn_Predictions
    )
    SELECT 
        RiskDecile,
        COUNT(*) AS TotalCount,
        SUM(ActualChurn) AS ActualChurners,
        ROUND(AVG(ChurnProbability)*100, 2) AS AvgRiskPct,
        ROUND(SUM(CustomerLifetimeValue), 2) AS DecileCLV
    FROM Deciles
    GROUP BY RiskDecile
    ORDER BY RiskDecile;
    """
    decile_res = pd.read_sql_query(decile_query, conn)
    conn.close()
    print(decile_res.to_string(index=False))

    # ---------------------------------------------------------
    # PROMPT 14: Save Model & Scaler
    # ---------------------------------------------------------
    print("\n--- PHASE 9: Saving Models ---")
    joblib.dump(best_model, 'models/bank_churn_model.pkl')
    joblib.dump(scaler, 'models/scaler.pkl')
    
    # Save the feature columns so Streamlit knows exactly what to feed the scaler
    joblib.dump(X_train.columns.tolist(), 'models/feature_cols.pkl')
    
    print("Models and artifacts saved successfully to models/ directory.")
    print("PIPELINE COMPLETE.")

if __name__ == "__main__":
    main()
