import streamlit as st

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Project Architecture",
    page_icon="🏗",
    layout="wide"
)

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

.arch-card{
    background:#F8F9FA;
    padding:18px;
    border-radius:12px;
    border-left:8px solid #2E86C1;
    margin-bottom:10px;
}

.step{
    background:#EAF2F8;
    padding:12px;
    border-radius:10px;
    text-align:center;
    font-weight:bold;
    color:#1B4F72;
}

.arrow{
    text-align:center;
    font-size:30px;
    font-weight:bold;
}

.title{
    text-align:center;
    color:#1F618D;
    font-size:38px;
    font-weight:bold;
}

.subtitle{
    text-align:center;
    color:gray;
    font-size:18px;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER
# =====================================================

st.markdown(
    "<div class='title'>🏗 Healthcare Billing Analytics Platform</div>",
    unsafe_allow_html=True
)

st.markdown(
    "<div class='subtitle'>End-to-End ETL Architecture using Star Schema</div>",
    unsafe_allow_html=True
)

st.divider()

# =====================================================
# PROJECT OVERVIEW
# =====================================================

st.subheader("📌 Project Overview")

st.info("""
This project implements a complete ETL pipeline for a Healthcare Billing Analytics Platform.

The pipeline extracts data from CSV files, validates and transforms it,
loads it into a MySQL Data Warehouse designed using a Star Schema,
and visualizes insights through an interactive Streamlit dashboard.
""")

st.divider()

# =====================================================
# ARCHITECTURE FLOW
# =====================================================

st.subheader("🏗 End-to-End Architecture")

steps = [
    ("📄 Source Layer", "CSV Files\nPatient\nDoctor\nDepartment\nTime\nBilling"),
    ("📥 Data Extraction", "Python\nPandas"),
    ("📂 Landing Layer", "landing_* tables"),
    ("🧹 Validation & Cleansing", "Trim\nDuplicates\nValidation"),
    ("📂 Raw Layer", "raw_* tables"),
    ("🏢 Data Warehouse", "Dimension Tables\nFact Table"),
    ("⭐ Star Schema", "fact_billing\n+ Dimensions"),
    ("📊 Analytics", "KPIs\nCharts\nReports"),
    ("🌐 Streamlit Dashboard", "Interactive Dashboard")
]

for title, desc in steps:

    st.markdown(
        f"""
        <div class="step">
        <h3>{title}</h3>
        <p>{desc}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if title != steps[-1][0]:
        st.markdown(
            "<div class='arrow'>⬇</div>",
            unsafe_allow_html=True
        )

st.divider()

# =====================================================
# STAR SCHEMA
# =====================================================

st.subheader("⭐ Star Schema")

col1, col2, col3 = st.columns([1,2,1])

with col2:

    st.code("""

                 dim_patient
                      │
                      │
dim_doctor ───── fact_billing ───── dim_time
                      │
                      │
               dim_department

""")

st.success("One Fact Table connected to Four Dimension Tables.")

st.divider()

# =====================================================
# LAYERS
# =====================================================

st.subheader("📦 Architecture Layers")

col1, col2 = st.columns(2)

with col1:

    st.markdown("""
<div class="arch-card">

### 📄 Source Layer

- patient.csv
- doctor.csv
- department.csv
- time.csv
- billing.csv

</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div class="arch-card">

### 📥 ETL Layer

- Extract Data
- Generic Loader
- Landing Layer
- Validation
- Cleansing
- Raw Layer

</div>
""", unsafe_allow_html=True)

with col2:

    st.markdown("""
<div class="arch-card">

### 🏢 Data Warehouse

- dim_patient
- dim_doctor
- dim_department
- dim_time
- fact_billing

</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div class="arch-card">

### 📊 Reporting Layer

- KPI Dashboard
- Revenue Analysis
- Department Analysis
- Doctor Analysis
- Billing Analysis

</div>
""", unsafe_allow_html=True)

st.divider()

# =====================================================
# TECHNOLOGY STACK
# =====================================================

st.subheader("🛠 Technology Stack")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.success("🐍 Python")

with c2:
    st.success("🗄 MySQL")

with c3:
    st.success("📊 Pandas")

with c4:
    st.success("🌐 Streamlit")

st.divider()

# =====================================================
# ETL COMPONENTS
# =====================================================

st.subheader("⚙ ETL Components")

etl = {
    "Extract": "Reads CSV files into Pandas DataFrames.",
    "Landing": "Stores an untouched copy of the source data.",
    "Raw": "Applies data cleansing and validation.",
    "Warehouse": "Loads cleaned data into dimensions and fact table.",
    "Analytics": "Generates KPIs and business reports."
}

for key, value in etl.items():
    with st.expander(key):
        st.write(value)

st.divider()

# =====================================================
# PROJECT FLOW SUMMARY
# =====================================================

st.subheader("📈 Complete Data Flow")

st.success("""
CSV Files

⬇

Extract Data

⬇

Landing Tables

⬇

Validation & Cleansing

⬇

Raw Tables

⬇

Dimension Tables

⬇

Fact Table

⬇

Star Schema

⬇

Interactive Dashboard
""")

st.divider()

st.caption(
    "Healthcare Billing Analytics Platform | Project Architecture"
)