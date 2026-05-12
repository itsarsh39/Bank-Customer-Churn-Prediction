import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import joblib
import shap
import os

# Set up page configurations
st.set_page_config(
    page_title="Bank Customer Churn Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Helper Functions & Caching ---
@st.cache_resource
def load_models():
    """Load the trained model, scaler, and expected feature columns."""
    try:
        model = joblib.load('models/bank_churn_model.pkl')
        scaler = joblib.load('models/scaler.pkl')
        feature_cols = joblib.load('models/feature_cols.pkl')
        return model, scaler, feature_cols
    except Exception as e:
        st.error("Model files not found. Please run the model_pipeline.py first.")
        return None, None, None

@st.cache_data
def load_data():
    """Load the cleaned dataset for dashboard overviews."""
    try:
        return pd.read_csv('data/churn_cleaned.csv')
    except:
        try:
            return pd.read_csv('data/churn_modelling.csv')
        except:
            return None

model, scaler, feature_cols = load_models()
df = load_data()

# Sidebar Navigation
url_params = st.query_params
st.sidebar.title("🏦 Bank Churn Prediction")
st.sidebar.markdown("Navigate through the analytics modules:")
page = st.sidebar.radio("Go to", ["1. Overview Dashboard", "2. Individual Customer Scorer", "3. What-If Simulator"])


def extract_input_features(col1, col2, col3):
    """Reusable UI block for gathering customer inputs."""
    with col1:
        credit_score = st.slider("Credit Score", 300, 850, 650)
        age = st.slider("Age", 18, 92, 40)
        tenure = st.slider("Tenure (Years)", 0, 10, 5)
        
    with col2:
        balance = st.number_input("Account Balance ($)", min_value=0.0, value=50000.0, step=1000.0)
        salary = st.number_input("Estimated Salary ($)", min_value=0.0, value=60000.0, step=1000.0)
        num_products = st.selectbox("Number of Products", [1, 2, 3, 4], index=1)
        
    with col3:
        geography = st.selectbox("Geography", ["France", "Germany", "Spain"])
        gender = st.selectbox("Gender", ["Female", "Male"])
        is_active = st.selectbox("Is Active Member?", ["Yes", "No"])
        has_crcard = st.selectbox("Has Credit Card?", ["Yes", "No"])
        
    return {
        'CreditScore': credit_score,
        'Age': age,
        'Tenure': tenure,
        'Balance': balance,
        'NumOfProducts': num_products,
        'HasCrCard': 1 if has_crcard == "Yes" else 0,
        'IsActiveMember': 1 if is_active == "Yes" else 0,
        'EstimatedSalary': salary,
        'Geography': geography,
        'Gender': gender
    }

def preprocess_input(input_dict, feature_cols):
    """Applies the same feature engineering as training pipeline."""
    df_in = pd.DataFrame([input_dict])
    
    # 1. Base logic
    df_in['Gender'] = df_in['Gender'].map({'Female': 0, 'Male': 1})
    
    # Feature Engineering
    df_in['BalanceSalaryRatio'] = df_in['Balance'] / (df_in['EstimatedSalary'] + 1)
    
    # Binning
    df_in['CreditScoreBucket'] = pd.cut(df_in['CreditScore'], bins=[0, 580, 670, 740, 800, 900], labels=['Poor', 'Fair', 'Good', 'VeryGood', 'Excellent'])
    df_in['AgeBucket'] = pd.cut(df_in['Age'], bins=[0, 25, 35, 45, 55, 65, 100], labels=['Young', 'EarlyMid', 'LateMid', 'Senior', 'PreElderly', 'Elderly'])
    
    # Engineered binary traits
    df_in['HasZeroBalance'] = (df_in['Balance'] == 0).astype(int)
    # Using 97198 as a hardcoded median for demonstration to avoid needing full dataset stats
    median_bal = 97198.54
    df_in['IsHighValue'] = ((df_in['Balance'] > median_bal) & (df_in['NumOfProducts'] >= 2)).astype(int)
    df_in['TenureAgeRatio'] = df_in['Tenure'] / (df_in['Age'] + 1)
    df_in['EngagementScore'] = df_in['IsActiveMember'] + df_in['HasCrCard'] + df_in['NumOfProducts']
    
    # Dummies
    df_in = pd.get_dummies(df_in, columns=['Geography', 'CreditScoreBucket', 'AgeBucket'])
    
    # Align to expected training columns
    for col in feature_cols:
        if col not in df_in.columns:
            df_in[col] = 0
            
    df_in = df_in[feature_cols] # Ensure order
    return df_in

# --- PAGE 1: Overview Dashboard ---
if page == "1. Overview Dashboard":
    st.title("📊 Bank Churn Overview Dashboard")
    st.markdown("Macro-level analytics on the customer base and churn risk.")
    
    if df is not None:
        # Calculate KPIs
        total_customers = len(df)
        churn_rate = df['Exited'].mean() if 'Exited' in df.columns else 0.204
        
        # Estimate Revenue At Risk using generic rule: 2% of salary of all churned customers
        if 'Exited' in df.columns:
            rev_at_risk = df[df['Exited'] == 1]['EstimatedSalary'].sum() * 0.02
        else:
            rev_at_risk = df['EstimatedSalary'].sum() * 0.02 * 0.2
            
        high_risk_count = int(total_customers * churn_rate)
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Customers", f"{total_customers:,.0f}")
        col2.metric("Overall Churn Rate", f"{churn_rate*100:.1f}%")
        col3.metric("Revenue at Risk", f"${rev_at_risk:,.0f}")
        col4.metric("High-Risk Count", f"{high_risk_count:,.0f}")
        
        st.divider()
        
        # Visuals
        row1_col1, row1_col2 = st.columns(2)
        
        with row1_col1:
            if 'Geography' in df.columns and 'Exited' in df.columns:
                geo_churn = df.groupby('Geography')['Exited'].mean().reset_index()
                fig_geo = px.bar(geo_churn, x='Geography', y='Exited', 
                                 title='Churn Rate by Geography',
                                 labels={'Exited': 'Churn Probability'},
                                 color='Geography', color_discrete_sequence=px.colors.qualitative.Pastel)
                fig_geo.update_layout(yaxis_tickformat='.1%')
                st.plotly_chart(fig_geo, use_container_width=True)
                
        with row1_col2:
            if 'Age' in df.columns and 'Exited' in df.columns:
                df['AgeGroup'] = pd.cut(df['Age'], bins=[18, 25, 35, 45, 55, 65, 100])
                age_churn = df.groupby('AgeGroup')['Exited'].mean().reset_index()
                age_churn['AgeGroup'] = age_churn['AgeGroup'].astype(str)
                fig_age = px.bar(age_churn, x='AgeGroup', y='Exited',
                                 title='Churn Rate by Age Group',
                                 color='Exited', color_continuous_scale='Reds')
                fig_age.update_layout(yaxis_tickformat='.1%')
                st.plotly_chart(fig_age, use_container_width=True)

        st.markdown("### Customer CLV Segments")
        st.markdown("*(Simulated distribution based on $50K median CLV)*")
        # Creating a dummy distribution for identical visuals without needing real-time inference on 10k rows
        seg_data = {'Segment': ['High Value Safe', 'Low Risk', 'High Value AT RISK', 'Low Value AT RISK'],
                    'Count': [3500, 4400, 800, 1300]}
        fig_pie = px.pie(seg_data, values='Count', names='Segment', title="Customer Portfolio Segmentation",
                         color='Segment', color_discrete_map={'High Value Safe': 'darkgreen', 'Low Risk': 'lightgreen',
                                                              'High Value AT RISK': 'darkred', 'Low Value AT RISK': 'lightcoral'})
        st.plotly_chart(fig_pie, use_container_width=True)
            
    else:
        st.warning("Data not found. Please ensure 'data/churn_cleaned.csv' exists.")

# --- PAGE 2: Individual Customer Scorer ---
elif page == "2. Individual Customer Scorer":
    st.title("🎯 Individual Customer Risk Scorer")
    st.markdown("Score an individual customer to determine likelihood of churn and explain key risk factors.")
    
    with st.form("customer_input_form"):
        col1, col2, col3 = st.columns(3)
        inputs = extract_input_features(col1, col2, col3)
        submit = st.form_submit_button("Predict Churn Risk")
        
    if submit and model is not None:
        df_in = preprocess_input(inputs, feature_cols)
        X_scaled = scaler.transform(df_in)
        
        prob = model.predict_proba(X_scaled)[0][1]
        
        st.divider()
        res_col1, res_col2 = st.columns([1, 2])
        
        with res_col1:
            st.markdown("### Churn Probability")
            color = "green" if prob < 0.3 else "orange" if prob < 0.6 else "red"
            st.markdown(f"<h1 style='text-align: center; color: {color}; font-size: 4rem;'>{prob*100:.1f}%</h1>", unsafe_allow_html=True)
            
            # Segment
            rev = inputs['EstimatedSalary'] * 0.02
            life = 5 * (1 - prob)
            clv = rev * life
            
            # Using 1000 arbitrary threshold for display logic
            if clv > 1000 and prob > 0.5:
                seg = "High Value AT RISK"
                seg_color = "red"
            elif clv <= 1000 and prob > 0.5:
                seg = "Low Value AT RISK"
                seg_color = "orange"
            elif clv > 1000 and prob <= 0.5:
                seg = "High Value Safe"
                seg_color = "green"
            else:
                seg = "Low Risk"
                seg_color = "lightgreen"
                
            st.markdown(f"<h3 style='text-align: center;'>CLV Segment: <span style='color: {seg_color};'>{seg}</span></h3>", unsafe_allow_html=True)
            st.markdown(f"<p style='text-align: center;'>Estimated CLV: ${clv:,.2f}</p>", unsafe_allow_html=True)

        with res_col2:
            st.markdown("### Top Risk Factors (SHAP Explanation)")
            try:
                explainer = shap.TreeExplainer(model)
                shap_vals = explainer.shap_values(X_scaled)
                # Ensure shap_vals targets the positive class correctly across SHAP versions
                if isinstance(shap_vals, list):
                    target_vals = shap_vals[1][0]
                elif len(np.array(shap_vals).shape) == 3:
                    target_vals = np.array(shap_vals)[0, :, 1]
                else:
                    target_vals = shap_vals[0]
                
                # Get top 3 features for this individual
                feature_importances = pd.DataFrame({
                    'Feature': feature_cols,
                    'SHAP Value': target_vals
                })
                # Sort absolute magnitudes
                feature_importances['AbsVal'] = feature_importances['SHAP Value'].abs()
                top_features = feature_importances.sort_values(by='AbsVal', ascending=False).head(5)
                
                # Create horizontal bar for top factors
                fig_shap = px.bar(top_features, x='SHAP Value', y='Feature', orientation='h',
                                  color='SHAP Value', color_continuous_scale=['green', 'red'],
                                  title="Features driving this customer's score")
                fig_shap.update_layout(yaxis={'categoryorder':'total ascending'})
                st.plotly_chart(fig_shap, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not generate SHAP explanation: {e}")

# --- PAGE 3: What-If Simulator ---
elif page == "3. What-If Simulator":
    st.title("🎛️ What-If Simulator")
    st.markdown("Adjust customer attributes in real-time to see how retention strategies affect churn probability.")
    
    if model is None:
        st.warning("Model not found.")
    else:
        # Side by side: sliders on left, live result on right
        col_left, col_right = st.columns([1, 1])
        
        with col_left:
            st.subheader("Tweak Customer Profile")
            credit_score = st.slider("Credit Score", 300, 850, 600)
            age = st.slider("Age", 18, 92, 50)
            tenure = st.slider("Tenure (Years)", 0, 10, 2)
            balance = st.number_input("Account Balance", min_value=0.0, value=120000.0, step=1000.0)
            salary = st.number_input("Estimated Salary", min_value=0.0, value=80000.0, step=1000.0)
            num_products = st.selectbox("Products Used", [1, 2, 3, 4], index=0)
            geography = st.selectbox("Geography", ["France", "Germany", "Spain"], index=1) # Germany high risk
            gender = st.selectbox("Gender", ["Female", "Male"], index=0) # Female high risk
            is_active = st.selectbox("Active Member?", ["Yes", "No"], index=1)
            has_crcard = st.selectbox("Has Credit Card?", ["Yes", "No"], index=0)
            
        inputs = {
            'CreditScore': credit_score, 'Age': age, 'Tenure': tenure, 'Balance': balance,
            'NumOfProducts': num_products, 'HasCrCard': 1 if has_crcard == "Yes" else 0,
            'IsActiveMember': 1 if is_active == "Yes" else 0, 'EstimatedSalary': salary,
            'Geography': geography, 'Gender': gender
        }
        
        df_in = preprocess_input(inputs, feature_cols)
        X_scaled = scaler.transform(df_in)
        prob = model.predict_proba(X_scaled)[0][1]
        
        with col_right:
            st.subheader("Real-Time Churn Probability")
            
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=prob * 100,
                number={'suffix': "%", 'valueformat': ".1f"},
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Probability of Leaving"},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "black"},
                    'steps': [
                        {'range': [0, 30], 'color': "lightgreen"},
                        {'range': [30, 60], 'color': "orange"},
                        {'range': [60, 100], 'color': "red"}
                    ]
                }
            ))
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            st.info("💡 **Tip:** Try toggling 'Active Member?' to Yes, or changing the Number of Products to 2 to see the risk drop!")
