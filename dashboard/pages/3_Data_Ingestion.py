import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Data Ingestion",
    page_icon="📥",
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

st.title("📥 Data Ingestion")

st.markdown("""
This page shows how the source CSV files are loaded into the **Landing Layer**
and then transformed into the **Raw Layer** before entering the Data Warehouse.
""")

st.divider()

# =====================================================
# ETL FLOW
# =====================================================

st.subheader("🔄 Data Ingestion Flow")

st.info("""
CSV Files

⬇

Landing Tables

⬇

Validation & Cleansing

⬇

Raw Tables
""")

st.divider()

# =====================================================
# LANDING TABLE COUNTS
# =====================================================

st.subheader("📂 Landing Layer")

landing_tables = [
    "landing_patient",
    "landing_doctor",
    "landing_department",
    "landing_time",
    "landing_billing"
]

cols = st.columns(len(landing_tables))

for i, table in enumerate(landing_tables):

    with cols[i]:

        st.metric(
            table.replace("landing_", "").title(),
            get_count(table)
        )

st.divider()

# =====================================================
# RAW TABLE COUNTS
# =====================================================

st.subheader("🧹 Raw Layer")

raw_tables = [
    "raw_patient",
    "raw_doctor",
    "raw_department",
    "raw_time",
    "raw_billing"
]

cols = st.columns(len(raw_tables))

for i, table in enumerate(raw_tables):

    with cols[i]:

        st.metric(
            table.replace("raw_", "").title(),
            get_count(table)
        )

st.divider()

# =====================================================
# DATA PREVIEW
# =====================================================

st.subheader("📋 Preview Tables")

table = st.selectbox(
    "Select Table",
    landing_tables + raw_tables
)

df = get_sample(table)

st.dataframe(
    df,
    use_container_width=True
)

st.divider()

# =====================================================
# ETL STATUS
# =====================================================

st.subheader("✅ ETL Status")

status = pd.DataFrame({

    "Stage":[
        "CSV Files",
        "Landing Layer",
        "Validation",
        "Raw Layer"
    ],

    "Status":[
        "Completed",
        "Completed",
        "Completed",
        "Completed"
    ]

})

st.dataframe(
    status,
    hide_index=True,
    use_container_width=True
)

st.divider()

# =====================================================
# PROJECT STATISTICS
# =====================================================

st.subheader("📊 Data Summary")

summary = pd.DataFrame({

    "Layer":[
        "Landing",
        "Raw"
    ],

    "Tables":[
        5,
        5
    ],

    "Total Records":[
        sum(get_count(t) for t in landing_tables),
        sum(get_count(t) for t in raw_tables)
    ]

})

st.dataframe(
    summary,
    hide_index=True,
    use_container_width=True
)

st.divider()

# =====================================================
# SUCCESS MESSAGE
# =====================================================

st.success("""
✔ CSV files successfully extracted.

✔ Data loaded into Landing Layer.

✔ Validation and cleansing completed.

✔ Clean data loaded into Raw Layer.
""")

st.caption(
    "Healthcare Billing Analytics Platform | Data Ingestion"
)