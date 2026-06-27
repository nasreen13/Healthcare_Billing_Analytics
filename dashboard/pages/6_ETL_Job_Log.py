import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ETL Monitoring",
    page_icon="📋",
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
def load_jobs():

    try:
        return pd.read_sql(
            """
            SELECT *
            FROM etl_job_log
            ORDER BY job_id DESC
            """,
            engine
        )

    except:
        return pd.DataFrame()

# =====================================================
# HEADER
# =====================================================

st.title("📋 ETL Monitoring Dashboard")

st.markdown("""
Monitor ETL execution status, job history,
records processed and execution summary.
""")

st.divider()

# =====================================================
# REFRESH
# =====================================================

if st.button("🔄 Refresh Dashboard"):

    st.cache_data.clear()

    st.rerun()

jobs = load_jobs()

# =====================================================
# KPI SECTION
# =====================================================

if jobs.empty:

    total_jobs = 0
    success = 0
    failed = 0
    records = 0

else:

    total_jobs = len(jobs)

    success = len(
        jobs[jobs["status"] == "SUCCESS"]
    )

    failed = len(
        jobs[jobs["status"] == "FAILED"]
    )

    records = jobs["records_processed"].sum()

st.subheader("📊 ETL Summary")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "Total Jobs",
        total_jobs
    )

with c2:
    st.metric(
        "Successful",
        success
    )

with c3:
    st.metric(
        "Failed",
        failed
    )

with c4:
    st.metric(
        "Records Processed",
        records
    )

st.divider()

# =====================================================
# PROGRESS
# =====================================================

st.subheader("🚀 ETL Progress")

if failed == 0 and total_jobs > 0:

    st.progress(100)

    st.success("All ETL Jobs Completed Successfully")

elif total_jobs == 0:

    st.progress(0)

    st.warning("No ETL Jobs Found")

else:

    percent = int((success / total_jobs) * 100)

    st.progress(percent)

    st.error("Some ETL Jobs Failed")

st.divider()

# =====================================================
# STATUS
# =====================================================

st.subheader("🟢 Pipeline Status")

status = pd.DataFrame({

    "Stage":[
        "CSV Extraction",
        "Landing Layer",
        "Raw Layer",
        "Dimensions",
        "Fact Table"
    ],

    "Status":[
        "🟢 Completed",
        "🟢 Completed",
        "🟢 Completed",
        "🟢 Completed",
        "🟢 Completed"
    ]

})

st.dataframe(
    status,
    hide_index=True,
    use_container_width=True
)

st.divider()

# =====================================================
# JOB HISTORY
# =====================================================

st.subheader("📜 Job History")

if jobs.empty:

    st.info("No ETL jobs have been logged yet.")

else:

    st.dataframe(
        jobs,
        use_container_width=True,
        hide_index=True
    )

st.divider()

# =====================================================
# LAST EXECUTION
# =====================================================

st.subheader("⏱ Latest Execution")

if not jobs.empty:

    latest = jobs.iloc[0]

    st.success(f"""
Job Name : {latest['job_name']}

Status : {latest['status']}

Records : {latest['records_processed']}

Remarks : {latest['remarks']}
""")

else:

    st.info("Run the ETL pipeline to generate execution history.")

st.divider()

# =====================================================
# ETL WORKFLOW
# =====================================================

st.subheader("🔄 ETL Workflow")

st.info("""
CSV Files

⬇

Extract

⬇

Landing

⬇

Validation

⬇

Raw

⬇

Dimensions

⬇

Fact Table

⬇

Dashboard
""")

st.divider()

# =====================================================
# ETL COMPONENTS
# =====================================================

st.subheader("⚙ ETL Components")

with st.expander("Extract"):
    st.write("Reads CSV files into Pandas DataFrames.")

with st.expander("Landing"):
    st.write("Stores source data without modification.")

with st.expander("Validation"):
    st.write("Performs trimming, duplicate removal and validation.")

with st.expander("Raw"):
    st.write("Stores cleaned and validated data.")

with st.expander("Warehouse"):
    st.write("Loads Dimension and Fact tables.")

st.divider()

st.success("✔ ETL Monitoring Dashboard Ready")

st.caption(
    "Healthcare Billing Analytics Platform | ETL Monitoring"
)