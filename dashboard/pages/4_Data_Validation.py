import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Data Validation & Cleansing",
    page_icon="🧹",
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
def load_patient_data():
    landing = pd.read_sql(
        "SELECT * FROM landing_patient",
        engine
    )

    raw = pd.read_sql(
        "SELECT * FROM raw_patient",
        engine
    )

    return landing, raw


landing_df, raw_df = load_patient_data()

# =====================================================
# VALIDATION METRICS
# =====================================================

duplicate_records = landing_df.duplicated(
    subset=["patient_id"]
).sum()

invalid_age = (
    (landing_df["age"] < 0) |
    (landing_df["age"] > 120)
).sum()

null_values = landing_df.isnull().sum().sum()

trimmed_records = (
    landing_df["patient_name"] != landing_df["patient_name"].str.strip()
).sum()

# =====================================================
# HEADER
# =====================================================

st.title("🧹 Data Validation & Cleansing")

st.markdown("""
This page demonstrates how raw hospital data is validated and cleaned
before loading it into the Data Warehouse.
""")

st.divider()

# =====================================================
# VALIDATION METRICS
# =====================================================

st.subheader("📊 Validation Summary")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Duplicate Records",
        duplicate_records
    )

with col2:
    st.metric(
        "Invalid Age",
        invalid_age
    )

with col3:
    st.metric(
        "Null Values",
        null_values
    )

with col4:
    st.metric(
        "Trimmed Records",
        trimmed_records
    )

st.divider()

# =====================================================
# VALIDATION RULES
# =====================================================

st.subheader("📋 Validation Rules")

rules = pd.DataFrame({

    "Column":[
        "patient_name",
        "gender",
        "city",
        "age",
        "patient_id"
    ],

    "Validation Rule":[
        "Trim leading/trailing spaces",
        "Trim leading/trailing spaces",
        "Trim leading/trailing spaces",
        "Age must be between 0 and 120",
        "Duplicate records removed"
    ]

})

st.dataframe(
    rules,
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# ETL FLOW
# =====================================================

st.subheader("🔄 Cleansing Process")

st.info("""
Landing Layer

⬇

Trim Spaces

⬇

Age Validation

⬇

Duplicate Removal

⬇

Load into Raw Layer
""")

st.divider()

# =====================================================
# BEFORE & AFTER PREVIEW
# =====================================================

st.subheader("📂 Before & After Data")

tab1, tab2 = st.tabs([
    "Landing Table",
    "Raw Table"
])

with tab1:

    st.write("Landing Layer (Original Data)")

    st.dataframe(
        landing_df.head(10),
        use_container_width=True
    )

with tab2:

    st.write("Raw Layer (Cleaned Data)")

    st.dataframe(
        raw_df.head(10),
        use_container_width=True
    )

st.divider()

# =====================================================
# VALIDATION STATUS
# =====================================================

st.subheader("✅ Validation Status")

status = pd.DataFrame({

    "Validation":[
        "Trim Spaces",
        "Duplicate Removal",
        "Age Validation",
        "Null Check",
        "Load to Raw Layer"
    ],

    "Status":[
        "✅ Completed",
        "✅ Completed",
        "✅ Completed",
        "✅ Completed",
        "✅ Completed"
    ]

})

st.dataframe(
    status,
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# DATA QUALITY SCORE
# =====================================================

st.subheader("🏆 Data Quality Score")

if duplicate_records == 0 and invalid_age == 0:
    score = 100
elif duplicate_records < 5 and invalid_age < 5:
    score = 90
else:
    score = 75

st.progress(score / 100)

st.success(f"Overall Data Quality Score : {score}%")

st.divider()

# =====================================================
# PROJECT NOTE
# =====================================================

st.info("""
✔ Data successfully extracted from CSV files.

✔ Data validated for duplicates, null values, and invalid ages.

✔ Clean data loaded into Raw Layer.

✔ Ready for Data Warehouse loading.
""")

st.caption(
    "Healthcare Billing Analytics Platform | Data Validation & Cleansing"
)