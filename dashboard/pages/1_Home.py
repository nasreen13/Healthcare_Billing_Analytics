import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Home",
    page_icon="🏠",
    layout="wide"
)

# =====================================================
# DATABASE CONNECTION
# =====================================================

encoded_password = quote_plus(DB_PASSWORD)

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
)

# =====================================================
# FUNCTIONS
# =====================================================

@st.cache_data
def load_kpis():

    patient_count = pd.read_sql(
        "SELECT COUNT(*) AS total FROM dim_patient",
        engine
    ).iloc[0]["total"]

    doctor_count = pd.read_sql(
        "SELECT COUNT(*) AS total FROM dim_doctor",
        engine
    ).iloc[0]["total"]

    department_count = pd.read_sql(
        "SELECT COUNT(*) AS total FROM dim_department",
        engine
    ).iloc[0]["total"]

    billing_count = pd.read_sql(
        "SELECT COUNT(*) AS total FROM fact_billing",
        engine
    ).iloc[0]["total"]

    revenue = pd.read_sql(
        """
        SELECT
        IFNULL(SUM(total_amount),0) AS revenue
        FROM fact_billing
        """,
        engine
    ).iloc[0]["revenue"]

    average_bill = pd.read_sql(
        """
        SELECT
        IFNULL(AVG(total_amount),0) AS average_bill
        FROM fact_billing
        """,
        engine
    ).iloc[0]["average_bill"]

    return (
        patient_count,
        doctor_count,
        department_count,
        billing_count,
        revenue,
        average_bill
    )

# =====================================================
# LOAD KPI DATA
# =====================================================

(
    patient_count,
    doctor_count,
    department_count,
    billing_count,
    revenue,
    average_bill
) = load_kpis()

# =====================================================
# HEADER
# =====================================================

st.title("🏥 Healthcare Billing Analytics Platform")

st.markdown("""
Welcome to the **Healthcare Billing Analytics Platform**.

This dashboard demonstrates an end-to-end ETL process using:

- Python
- Pandas
- MySQL
- Data Warehouse
- Star Schema
- Streamlit
""")

st.divider()

# =====================================================
# KPI CARDS
# =====================================================

st.subheader("📊 Key Performance Indicators")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "👨‍⚕️ Total Doctors",
        doctor_count
    )

with col2:
    st.metric(
        "🧑 Total Patients",
        patient_count
    )

with col3:
    st.metric(
        "🏥 Departments",
        department_count
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "🧾 Total Bills",
        billing_count
    )

with col5:
    st.metric(
        "💰 Total Revenue",
        f"₹ {revenue:,.2f}"
    )

with col6:
    st.metric(
        "💵 Average Bill",
        f"₹ {average_bill:,.2f}"
    )

st.divider()

# =====================================================
# PROJECT OVERVIEW
# =====================================================

st.subheader("📌 Project Workflow")

st.info("""
CSV Files

⬇

Extract Data

⬇

Landing Layer

⬇

Data Validation & Cleansing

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

# =====================================================
# STAR SCHEMA
# =====================================================

st.subheader("⭐ Star Schema")

st.code("""
                 dim_patient
                      |
                      |
dim_doctor ----- fact_billing ----- dim_time
                      |
                      |
              dim_department
""")

st.divider()

# =====================================================
# FEATURES
# =====================================================

st.subheader("🚀 Features")

feature1, feature2 = st.columns(2)

with feature1:

    st.success("✔ CSV Data Extraction")
    st.success("✔ Landing Layer")
    st.success("✔ Raw Layer")
    st.success("✔ Data Validation")
    st.success("✔ Star Schema")

with feature2:

    st.success("✔ Fact Table")
    st.success("✔ KPI Dashboard")
    st.success("✔ ETL Pipeline")
    st.success("✔ Streamlit Visualization")
    st.success("✔ MySQL Data Warehouse")

st.divider()

# =====================================================
# QUICK SUMMARY
# =====================================================

st.subheader("📈 Quick Summary")

summary = pd.DataFrame({
    "Metric": [
        "Patients",
        "Doctors",
        "Departments",
        "Bills",
        "Revenue"
    ],
    "Value": [
        patient_count,
        doctor_count,
        department_count,
        billing_count,
        f"₹ {revenue:,.2f}"
    ]
})

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

st.divider()

st.caption(
    "Healthcare Billing Analytics Platform | ETL | Data Warehouse | Streamlit"
)