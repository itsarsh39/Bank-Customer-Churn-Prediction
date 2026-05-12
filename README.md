# 🏦 Bank Customer Churn Prediction & Stop-Loss Strategy

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.0+-orange.svg)
![SHAP](https://img.shields.io/badge/SHAP-Explainable_AI-red.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B.svg)

## 📌 Problem Statement
A large European bank is experiencing a customer churn rate of **~20.4%**. Since acquiring a new customer costs 5–7x more than retaining an existing one, the bank is losing millions of dollars annually. This project provides an end-to-end data analytics and machine learning solution to:
1. **Understand** the root causes of churn through exploratory analysis.
2. **Predict** which customers are at high risk using a tuned Random Forest model.
3. **Explain** predictions visually using SHAP.
4. **Segment** customers via Customer Lifetime Value (CLV) to prioritize high-value retention targets.

## 📊 Dataset Description
The dataset contains 10,000 bank customer records.
* **Demographics**: Location (France, Germany, Spain), Gender, Age
* **Financials**: Credit Score, Balance, Estimated Salary
* **Behavioral**: Tenure, Number of Products, Has Credit Card, Is Active Member
* **Target**: `Exited` (1 = Churned, 0 = Stayed)

## 🛠️ Tech Stack
| Category | Tools |
|----------|-------|
| **Data Manipulation** | Pandas, NumPy |
| **Data Visualization** | Matplotlib, Seaborn, Plotly |
| **Machine Learning** | Scikit-Learn (Logistic Regression, Random Forest), XGBoost |
| **Explainability** | SHAP (TreeExplainer) |
| **Web Application** | Streamlit |

## 🚀 How to Run the Project
1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/bank-customer-churn-prediction.git
   cd bank-customer-churn-prediction
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Execute the End-to-End Pipeline (Cleaning, EDA, Training, Explainability):**
   ```bash
   python src/model_pipeline.py
   ```
   *(This script generates all plots, processes the data, and saves the trained models to the `models/` directory).*
   
4. **Run the Streamlit Dashboard:**
   ```bash
   streamlit run app.py
   ```

## 📁 Repository Structure
```text
bank-customer-churn-prediction/
├── data/
│   ├── churn_modelling.csv        # Original Dataset
│   └── churn_cleaned.csv          # Cleaned dataset (generated)
├── images/                        # EDA, SHAP, and Evaluation plots
├── models/
│   ├── bank_churn_model.pkl       # Saved Random Forest model
│   ├── scaler.pkl                 # StandardScaler object
│   └── feature_cols.pkl           # Feature mapping
├── notebooks/
│   └── bank_churn_analysis.ipynb  # Interactive data science notebook
├── src/
│   └── model_pipeline.py          # Core ML tracking & execution script
├── app.py                         # Streamlit multi-page dashboard application
├── requirements.txt               # Dependencies
└── README.md
```

## 💡 Key Business Recommendations
1. **Re-Engage Inactive Members:** Inactive members have the highest churn. Roll out zero-fee introductory investment periods or exclusive engagement rewards.
2. **Focus on the German Market:** Customers in Germany churn at significantly higher rates. Investigate local competitor offerings and regional account fees.
3. **Multi-Product Strategy:** Customers with only 1 product are at extreme risk. Upsell secondary products (e.g., credit cards to savings account holders) using customized pricing bundles.
4. **Targeted Support for Senior Customers:** Age strongly correlates with churn up to age 60. Offer dedicated "wealth transition" sessions or retirement preparation advisors to older demographics.

---
**Author**: [Your Name] | **LinkedIn**: [Link] | **Email**: [Link]
