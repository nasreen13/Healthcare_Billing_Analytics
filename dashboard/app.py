import streamlit as st

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Healthcare Billing Analytics Platform",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.main-header{
    font-size:42px;
    font-weight:bold;
    color:#0066CC;
    text-align:center;
}

.sub-header{
    font-size:22px;
    color:#444444;
    text-align:center;
}

.card{
    background-color:#F8F9FA;
    padding:20px;
    border-radius:10px;
    border:1px solid #E6E6E6;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================

st.markdown(
    "<div class='main-header'>🏥 Healthcare Billing Analytics Platform</div>",
    unsafe_allow_html=True
)

st.markdown(
    "<div class='sub-header'>ETL • Data Warehouse • Star Schema • Streamlit Dashboard</div>",
    unsafe_allow_html=True
)

st.divider()

# ==========================================
# PROJECT DESCRIPTION
# ==========================================

st.markdown("""
### 🎯 Project Objective

This project demonstrates an end-to-end **Healthcare Billing Analytics Platform**
using **Python, Pandas, MySQL, ETL, Data Warehouse, Star Schema, and Streamlit**.

The application extracts hospital billing data from CSV files, performs
validation and cleansing, loads it into a Data Warehouse, and presents
interactive dashboards for business analytics.
""")

st.divider()

# ==========================================
# TECHNOLOGIES
# ==========================================

st.subheader("🛠 Technologies Used")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.success("🐍 Python")

with col2:
    st.success("🗄 MySQL")

with col3:
    st.success("📊 Pandas")

with col4:
    st.success("🌐 Streamlit")

st.divider()

# ==========================================
# ETL FLOW
# ==========================================

st.subheader("🔄 ETL Pipeline")

st.info("""
CSV Files
⬇
Extract
⬇
Landing Layer
⬇
Validation & Cleansing
⬇
Raw Layer
⬇
Dimension Tables
⬇
Fact Table
⬇
Analytics Dashboard
""")

st.divider()

# ==========================================
# STAR SCHEMA
# ==========================================

st.subheader("⭐ Data Warehouse Model")

st.code("""
                dim_patient
                      |
                      |
dim_doctor ---- fact_billing ---- dim_time
                      |
                      |
              dim_department
""")

st.divider()

# ==========================================
# FEATURES
# ==========================================

st.subheader("🚀 Project Features")

st.markdown("""
- ✅ ETL Pipeline
- ✅ Landing Layer
- ✅ Raw Layer
- ✅ Data Validation & Cleansing
- ✅ Star Schema Data Warehouse
- ✅ Dimension Tables
- ✅ Fact Table
- ✅ Interactive Dashboard
- ✅ KPI Reporting
- ✅ Data Visualization
""")

st.divider()

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🏥 Healthcare Billing")

st.sidebar.success("Navigation")

st.sidebar.info("""
Use the pages on the left sidebar to explore:

🏠 Home

🏗 Project Architecture

📥 Data Ingestion

🧹 Data Validation

⭐ Warehouse Model

📋 ETL Job Log

📊 Analytics Dashboard

🔄 SCD Type 1

🕒 SCD Type 2

⚡ Incremental Loading

""")

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "Healthcare Billing Analytics Platform | ETL | Data Warehouse | Streamlit"
)