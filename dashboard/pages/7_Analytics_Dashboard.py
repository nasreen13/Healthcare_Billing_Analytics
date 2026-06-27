import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Analytics Dashboard",
    page_icon="📊",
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
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():

    query = """
    SELECT
        f.billing_key,
        f.total_amount,
        d.department_name,
        doc.doctor_name,
        p.patient_name,
        t.full_date,
        t.month,
        t.year
    FROM fact_billing f
    JOIN dim_patient p
        ON f.patient_key = p.patient_key
    JOIN dim_doctor doc
        ON f.doctor_key = doc.doctor_key
    JOIN dim_department d
        ON f.department_key = d.department_key
    JOIN dim_time t
        ON f.date_key = t.date_key
    """

    return pd.read_sql(query, engine)

df = load_data()

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.header("🎛 Filters")

department = st.sidebar.selectbox(
    "Department",
    ["All"] + sorted(df["department_name"].unique().tolist())
)

doctor = st.sidebar.selectbox(
    "Doctor",
    ["All"] + sorted(df["doctor_name"].unique().tolist())
)

if department != "All":
    df = df[df["department_name"] == department]

if doctor != "All":
    df = df[df["doctor_name"] == doctor]

# =====================================================
# HEADER
# =====================================================

st.title("📊 Healthcare Billing Analytics Dashboard")

st.markdown("Interactive Business Intelligence Dashboard")

st.divider()

# =====================================================
# KPI CARDS
# =====================================================

total_revenue = df["total_amount"].sum()
total_bills = len(df)
avg_bill = df["total_amount"].mean()
patients = df["patient_name"].nunique()
doctors = df["doctor_name"].nunique()
departments = df["department_name"].nunique()

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("💰 Revenue", f"₹ {total_revenue:,.2f}")

with c2:
    st.metric("🧾 Bills", total_bills)

with c3:
    st.metric("💵 Avg Bill", f"₹ {avg_bill:,.2f}")

c4, c5, c6 = st.columns(3)

with c4:
    st.metric("🧑 Patients", patients)

with c5:
    st.metric("👨‍⚕️ Doctors", doctors)

with c6:
    st.metric("🏥 Departments", departments)

st.divider()

# =====================================================
# CHARTS
# =====================================================

col1, col2 = st.columns(2)

with col1:

    dept = (
        df.groupby("department_name")["total_amount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        dept,
        x="department_name",
        y="total_amount",
        title="Revenue by Department"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    pie = (
        df.groupby("department_name")["total_amount"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        pie,
        names="department_name",
        values="total_amount",
        title="Department Revenue Share"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# SECOND ROW
# =====================================================

col1, col2 = st.columns(2)

with col1:

    doctor_df = (
        df.groupby("doctor_name")["total_amount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        doctor_df,
        x="doctor_name",
        y="total_amount",
        title="Doctor-wise Revenue"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    patient_df = (
        df.groupby("patient_name")["total_amount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        patient_df,
        x="patient_name",
        y="total_amount",
        title="Patient-wise Billing"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# MONTHLY TREND
# =====================================================

trend = (
    df.groupby(["year", "month"])["total_amount"]
    .sum()
    .reset_index()
)

fig = px.line(
    trend,
    x="month",
    y="total_amount",
    color="year",
    markers=True,
    title="Monthly Revenue Trend"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# RECENT RECORDS
# =====================================================

st.subheader("📋 Recent Billing Records")

st.dataframe(
    df.sort_values("billing_key", ascending=False).head(10),
    use_container_width=True
)

st.divider()

st.success("✔ Dashboard generated successfully.")

st.caption(
    "Healthcare Billing Analytics Platform | Analytics Dashboard"
)