import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Warehouse Model",
    page_icon="🏢",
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
def get_count(table):
    query = f"SELECT COUNT(*) AS total FROM {table}"
    return int(pd.read_sql(query, engine).iloc[0]["total"])


@st.cache_data
def get_sample(table):
    query = f"SELECT * FROM {table} LIMIT 5"
    return pd.read_sql(query, engine)

# =====================================================
# HEADER
# =====================================================

st.title("🏢 Data Warehouse Model")

st.markdown("""
This page presents the **Healthcare Billing Data Warehouse**
designed using a **Star Schema**.

The warehouse consists of one **Fact Table**
surrounded by four **Dimension Tables**.
""")

st.divider()

# =====================================================
# STAR SCHEMA
# =====================================================

st.subheader("⭐ Star Schema")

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
# TABLE COUNTS
# =====================================================

st.subheader("📊 Warehouse Statistics")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Patients", get_count("dim_patient"))

with col2:
    st.metric("Doctors", get_count("dim_doctor"))

with col3:
    st.metric("Departments", get_count("dim_department"))

with col4:
    st.metric("Time", get_count("dim_time"))

with col5:
    st.metric("Billing Facts", get_count("fact_billing"))

st.divider()

# =====================================================
# TABLE INFORMATION
# =====================================================

st.subheader("📋 Table Details")

table_info = pd.DataFrame({

    "Table":[
        "dim_patient",
        "dim_doctor",
        "dim_department",
        "dim_time",
        "fact_billing"
    ],

    "Purpose":[
        "Stores patient information",
        "Stores doctor information",
        "Stores department details",
        "Stores date information",
        "Stores billing transactions"
    ],

    "Table Type":[
        "Dimension",
        "Dimension",
        "Dimension",
        "Dimension",
        "Fact"
    ]

})

st.dataframe(
    table_info,
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# PRIMARY & FOREIGN KEYS
# =====================================================

st.subheader("🔑 Key Relationships")

keys = pd.DataFrame({

    "Table":[
        "dim_patient",
        "dim_doctor",
        "dim_department",
        "dim_time",
        "fact_billing"
    ],

    "Primary Key":[
        "patient_key",
        "doctor_key",
        "department_key",
        "date_key",
        "billing_key"
    ],

    "Foreign Keys":[
        "-",
        "-",
        "-",
        "-",
        "patient_key, doctor_key, department_key, date_key"
    ]

})

st.dataframe(
    keys,
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# SAMPLE DATA
# =====================================================

st.subheader("📂 Table Preview")

tables = [
    "dim_patient",
    "dim_doctor",
    "dim_department",
    "dim_time",
    "fact_billing"
]

selected = st.selectbox(
    "Choose Table",
    tables
)

st.dataframe(
    get_sample(selected),
    use_container_width=True
)

st.divider()

# =====================================================
# STAR SCHEMA BENEFITS
# =====================================================

st.subheader("🚀 Why Star Schema?")

benefits = pd.DataFrame({

    "Feature":[
        "Fast Query Performance",
        "Simple Structure",
        "Easy Reporting",
        "Reduced Joins",
        "Business Friendly"
    ],

    "Description":[
        "Optimized for analytical queries",
        "One Fact with multiple Dimensions",
        "Supports BI dashboards",
        "Efficient aggregations",
        "Easy to understand"
    ]

})

st.dataframe(
    benefits,
    hide_index=True,
    use_container_width=True
)

st.divider()

# =====================================================
# DATA WAREHOUSE FLOW
# =====================================================

st.subheader("🔄 Data Warehouse Flow")

st.info("""
CSV Files

⬇

Landing Layer

⬇

Raw Layer

⬇

Dimension Tables

⬇

Fact Table

⬇

Star Schema

⬇

Business Analytics Dashboard
""")

st.divider()

# =====================================================
# DIMENSION DESCRIPTIONS
# =====================================================

st.subheader("📖 Dimension Descriptions")

with st.expander("👤 dim_patient"):
    st.write("""
Stores patient master information.

**Primary Key:** patient_key

Contains:
- Patient ID
- Name
- Gender
- Age
- City
""")

with st.expander("👨‍⚕️ dim_doctor"):
    st.write("""
Stores doctor information.

**Primary Key:** doctor_key

Contains:
- Doctor Name
- Specialization
- Department
""")

with st.expander("🏥 dim_department"):
    st.write("""
Stores hospital department details.

**Primary Key:** department_key
""")

with st.expander("📅 dim_time"):
    st.write("""
Stores date attributes.

**Primary Key:** date_key

Contains:
- Date
- Month
- Quarter
- Year
""")

with st.expander("💰 fact_billing"):
    st.write("""
Stores billing transactions.

Foreign Keys:

- patient_key
- doctor_key
- department_key
- date_key

Measures:

- consultation_fee
- treatment_cost
- lab_cost
- total_amount
""")

st.divider()

st.success("✅ Data Warehouse successfully created using Star Schema.")

st.caption(
    "Healthcare Billing Analytics Platform | Warehouse Model"
)