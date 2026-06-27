import streamlit as st
import pandas as pd
import random
import time
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Incremental Loading Simulator",
    page_icon="⚡",
    layout="wide"
)

# =====================================================
# CSS
# =====================================================

st.markdown("""
<style>

.big{
font-size:36px;
font-weight:bold;
color:#1565C0;
}

.box{
background:#F5F5F5;
padding:20px;
border-radius:10px;
border:1px solid #DDDDDD;
}

</style>
""",unsafe_allow_html=True)

# =====================================================
# DATABASE
# =====================================================

encoded_password = quote_plus(DB_PASSWORD)

engine=create_engine(
f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
)

# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():

    return pd.read_sql("""

    SELECT
        patient_key,
        patient_id,
        patient_name,
        gender,
        age,
        city

    FROM dim_patient

    WHERE is_current='Y'

    ORDER BY patient_id

    """,engine)

warehouse=load_data()

# =====================================================
# HEADER
# =====================================================

st.markdown(
"<div class='big'>⚡ Incremental Loading Simulator</div>",
unsafe_allow_html=True
)

st.write("""
This simulator demonstrates how an Incremental ETL process compares incoming source data with existing warehouse data.

Only new and changed records are processed.
""")

st.divider()

# =====================================================
# KPI
# =====================================================

c1,c2=st.columns(2)

with c1:

    st.metric(
        "Warehouse Records",
        len(warehouse)
    )

with c2:

    st.metric(
        "Incoming Records",
        len(warehouse)
    )

st.divider()

# =====================================================
# SIMULATION
# =====================================================

st.subheader("Simulation Type")

simulation=st.radio(

"",
[
"No Changes",
"Updated Records",
"New Records",
"Mixed Scenario"
]

)

st.divider()

# =====================================================
# CREATE SOURCE COPY
# =====================================================

incoming=warehouse.copy()

if simulation=="Updated Records":

    sample=incoming.sample(3)

    for index in sample.index:

        incoming.loc[index,"age"]+=1

elif simulation=="New Records":

    last=int(
        incoming.patient_id.str.replace("P","").astype(int).max()
    )

    for i in range(2):

        incoming.loc[len(incoming)]=[
            999+i,
            f"P{last+i+1}",
            f"Patient {i+1}",
            "Male",
            30,
            "Chennai"
        ]

elif simulation=="Mixed Scenario":

    sample=incoming.sample(3)

    for index in sample.index:

        incoming.loc[index,"city"]="Bangalore"

    last=int(
        incoming.patient_id.str.replace("P","").astype(int).max()
    )

    for i in range(2):

        incoming.loc[len(incoming)]=[
            999+i,
            f"P{last+i+1}",
            f"New Patient {i+1}",
            "Female",
            25,
            "Hyderabad"
        ]

st.subheader("Incoming Source Data")

st.dataframe(

incoming.head(10),

use_container_width=True

)

run=st.button("🚀 Run Incremental ETL")

# =====================================================
# PART 2 - INCREMENTAL COMPARISON ENGINE
# =====================================================

if run:

    start_time = time.time()

    inserted = []
    updated = []
    skipped = []

    warehouse_lookup = warehouse.set_index("patient_id").to_dict("index")

    progress = st.progress(0)

    total_records = len(incoming)

    for i, (_, source_row) in enumerate(incoming.iterrows()):

        patient_id = source_row["patient_id"]

        # -----------------------------------------
        # NEW RECORD
        # -----------------------------------------

        if patient_id not in warehouse_lookup:

            inserted.append(source_row.to_dict())

        else:

            target_row = warehouse_lookup[patient_id]

            changed_columns = []

            if source_row["patient_name"] != target_row["patient_name"]:
                changed_columns.append("patient_name")

            if source_row["gender"] != target_row["gender"]:
                changed_columns.append("gender")

            if int(source_row["age"]) != int(target_row["age"]):
                changed_columns.append("age")

            if source_row["city"] != target_row["city"]:
                changed_columns.append("city")

            if len(changed_columns) == 0:

                skipped.append({
                    "patient_id": patient_id,
                    "reason": "No Changes"
                })

            else:

                updated.append({

                    "patient_id": patient_id,

                    "changed_columns": ", ".join(changed_columns),

                    "old_city": target_row["city"],

                    "new_city": source_row["city"],

                    "old_age": target_row["age"],

                    "new_age": source_row["age"]

                })

        progress.progress(int(((i + 1) / total_records) * 100))

    end_time = time.time()

    execution_time = round(end_time - start_time, 3)

    # ============================================
    # STORE RESULTS
    # ============================================

    st.session_state["inserted"] = inserted
    st.session_state["updated"] = updated
    st.session_state["skipped"] = skipped
    st.session_state["execution_time"] = execution_time

    # ============================================
    # KPI
    # ============================================

    st.divider()

    st.subheader("📊 Incremental Load Summary")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "🟢 Inserted",
            len(inserted)
        )

    with c2:
        st.metric(
            "🟡 Updated",
            len(updated)
        )

    with c3:
        st.metric(
            "⚪ Skipped",
            len(skipped)
        )

    with c4:
        st.metric(
            "⏱ Execution Time",
            f"{execution_time} sec"
        )

    st.divider()

    # ============================================
    # INSERTED
    # ============================================

    st.subheader("🟢 New Records")

    if inserted:

        st.dataframe(
            pd.DataFrame(inserted),
            use_container_width=True
        )

    else:

        st.success("No New Records")

    st.divider()

    # ============================================
    # UPDATED
    # ============================================

    st.subheader("🟡 Updated Records")

    if updated:

        st.dataframe(
            pd.DataFrame(updated),
            use_container_width=True
        )

    else:

        st.success("No Updated Records")

    st.divider()

    # ============================================
    # SKIPPED
    # ============================================

    st.subheader("⚪ Skipped Records")

    if skipped:

        st.dataframe(
            pd.DataFrame(skipped),
            use_container_width=True
        )

    else:

        st.success("No Skipped Records")

# =====================================================
# PART 3 - SQL GENERATION & ETL LOG
# =====================================================

if "inserted" in st.session_state:

    inserted = st.session_state["inserted"]
    updated = st.session_state["updated"]
    skipped = st.session_state["skipped"]
    execution_time = st.session_state["execution_time"]

    st.divider()

    # =====================================================
    # GENERATED SQL
    # =====================================================

    st.subheader("💻 SQL Generated by ETL")

    tab1, tab2, tab3 = st.tabs([
        "INSERT",
        "UPDATE",
        "SKIPPED"
    ])

    # -----------------------------
    # INSERT SQL
    # -----------------------------

    with tab1:

        if inserted:

            for row in inserted:

                sql = f"""
INSERT INTO dim_patient
(
patient_id,
patient_name,
gender,
age,
city,
effective_date,
end_date,
is_current
)

VALUES
(
'{row['patient_id']}',
'{row['patient_name']}',
'{row['gender']}',
{row['age']},
'{row['city']}',
CURDATE(),
NULL,
'Y'
);
"""

                st.code(sql, language="sql")

        else:

            st.success("No INSERT statements generated.")

    # -----------------------------
    # UPDATE SQL
    # -----------------------------

    with tab2:

        if updated:

            for row in updated:

                sql = f"""
UPDATE dim_patient
SET
    age = {row['new_age']},
    city = '{row['new_city']}'
WHERE patient_id = '{row['patient_id']}'
AND is_current='Y';
"""

                st.code(sql, language="sql")

        else:

            st.success("No UPDATE statements generated.")

    # -----------------------------
    # SKIPPED
    # -----------------------------

    with tab3:

        if skipped:

            st.code(
                "-- No SQL generated.\n"
                "-- Record unchanged.\n"
                "-- ETL skipped processing."
            )

        else:

            st.success("No records skipped.")

    # =====================================================
    # ETL EXECUTION LOG
    # =====================================================

    st.divider()

    st.subheader("📜 ETL Execution Log")

    logs = []

    logs.append("09:45:01  Reading Source File")
    logs.append("09:45:02  Loading Warehouse Records")
    logs.append("09:45:03  Comparing Business Keys")

    if inserted:
        logs.append(f"09:45:04  New Records Found : {len(inserted)}")

    if updated:
        logs.append(f"09:45:05  Updated Records Found : {len(updated)}")

    if skipped:
        logs.append(f"09:45:06  Unchanged Records : {len(skipped)}")

    logs.append("09:45:07  Executing SQL")
    logs.append("09:45:08  Incremental Load Completed")

    for log in logs:
        st.code(log)

    # =====================================================
    # PERFORMANCE METRICS
    # =====================================================

    st.divider()

    st.subheader("📈 ETL Performance Metrics")

    metrics = pd.DataFrame({

        "Metric":[
            "Warehouse Records",
            "Incoming Records",
            "Compared",
            "Inserted",
            "Updated",
            "Skipped",
            "Execution Time"
        ],

        "Value":[
            len(warehouse),
            len(incoming),
            len(incoming),
            len(inserted),
            len(updated),
            len(skipped),
            f"{execution_time} sec"
        ]

    })

    st.dataframe(
        metrics,
        use_container_width=True,
        hide_index=True
    )

    # =====================================================
    # LEARNING SUMMARY
    # =====================================================

    st.divider()

    st.subheader("📘 Learning Summary")

    summary = pd.DataFrame({

        "Property":[
            "Load Type",
            "Compared Records",
            "Inserted",
            "Updated",
            "Skipped",
            "Benefit"
        ],

        "Value":[
            "Incremental Load",
            len(incoming),
            len(inserted),
            len(updated),
            len(skipped),
            "Only changed records processed"
        ]

    })

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

    # =====================================================
    # DECISION FLOW
    # =====================================================

    st.divider()

    st.subheader("🌳 Incremental ETL Decision Flow")

    st.code("""
Incoming Record

      │

      ▼

Business Key Exists?

      │

 ┌────┴─────┐

 │          │

NO         YES

 │          │

 ▼          ▼

INSERT   Compare Data

              │

      ┌───────┴────────┐

      │                │

Different        No Difference

      │                │

      ▼                ▼

UPDATE           SKIP
""")
    
# =====================================================
# PART 4 - DASHBOARD VISUALIZATION
# =====================================================

import plotly.express as px

if "inserted" in st.session_state:

    inserted = st.session_state["inserted"]
    updated = st.session_state["updated"]
    skipped = st.session_state["skipped"]
    execution_time = st.session_state["execution_time"]

    st.divider()

    # =====================================================
    # PIE CHART
    # =====================================================

    st.subheader("📊 Incremental Load Distribution")

    chart_df = pd.DataFrame({

        "Status":[
            "Inserted",
            "Updated",
            "Skipped"
        ],

        "Records":[
            len(inserted),
            len(updated),
            len(skipped)
        ]

    })

    fig = px.pie(

        chart_df,

        names="Status",

        values="Records",

        hole=0.45,

        title="Incremental ETL Result"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # =====================================================
    # BAR CHART
    # =====================================================

    st.divider()

    st.subheader("📈 Processing Statistics")

    fig = px.bar(

        chart_df,

        x="Status",

        y="Records",

        text="Records",

        title="Records Processed"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # =====================================================
    # ETL TIMELINE
    # =====================================================

    st.divider()

    st.subheader("🕒 Incremental Loading Timeline")

    timeline = pd.DataFrame({

        "Step":[
            "Read Incoming Batch",
            "Load Warehouse Records",
            "Compare Business Keys",
            "Detect Changes",
            "Generate SQL",
            "Execute Load",
            "Complete ETL"
        ],

        "Status":[
            "Completed",
            "Completed",
            "Completed",
            "Completed",
            "Completed",
            "Completed",
            "Completed"
        ]

    })

    st.dataframe(

        timeline,

        hide_index=True,

        use_container_width=True

    )

    # =====================================================
    # PROGRESS
    # =====================================================

    st.divider()

    st.subheader("⚡ ETL Progress")

    progress = st.progress(0)

    for i in range(101):

        progress.progress(i)

        if i % 20 == 0:

            time.sleep(0.01)

    st.success("Incremental Loading Completed Successfully")

    # =====================================================
    # FULL LOAD VS INCREMENTAL
    # =====================================================

    st.divider()

    st.subheader("⚖ Full Load vs Incremental Load")

    compare = pd.DataFrame({

        "Feature":[

            "Records Processed",

            "Execution Time",

            "Database Load",

            "Performance",

            "Recommended For"

        ],

        "Full Load":[

            len(incoming),

            "High",

            "High",

            "Slow",

            "Initial Load"

        ],

        "Incremental Load":[

            len(inserted)+len(updated),

            execution_time,

            "Low",

            "Fast",

            "Daily ETL"

        ]

    })

    st.dataframe(

        compare,

        hide_index=True,

        use_container_width=True

    )

    # =====================================================
    # FINAL RESULT
    # =====================================================

    st.divider()

    st.subheader("🏆 Final ETL Result")

    if len(inserted)+len(updated)==0:

        st.info("""

No changes detected.

No SQL executed.

Warehouse already up-to-date.

""")

    else:

        st.success(f"""

Incremental Load Completed Successfully

Inserted Records : {len(inserted)}

Updated Records : {len(updated)}

Skipped Records : {len(skipped)}

Execution Time : {execution_time} sec

""")

    # =====================================================
    # BUSINESS BENEFITS
    # =====================================================

    st.divider()

    st.subheader("💡 Business Benefits")

    benefits = pd.DataFrame({

        "Benefit":[

            "Faster ETL",

            "Reduced Database Load",

            "Lower Network Traffic",

            "Less Storage Usage",

            "Suitable for Daily Refresh",

            "Enterprise Standard"

        ],

        "Description":[

            "Processes only changed records",

            "Avoids unnecessary updates",

            "Transfers fewer records",

            "No duplicate loading",

            "Ideal for production systems",

            "Used in Informatica, SSIS, Talend"

        ]

    })

    st.dataframe(

        benefits,

        hide_index=True,

        use_container_width=True

    )

    # =====================================================
    # ETL ARCHITECTURE
    # =====================================================

    st.divider()

    st.subheader("🏗 Incremental ETL Workflow")

    st.code("""

Incoming Source Data

        │

        ▼

Business Key Lookup

        │

        ▼

Compare Existing Record

        │

 ┌──────┴───────────┐

 │                  │

New             Existing

 │                  │

 ▼                  ▼

INSERT       Compare Attributes

                    │

             ┌──────┴──────┐

             │             │

         Changed      No Change

             │             │

             ▼             ▼

         UPDATE         SKIP

                    │

                    ▼

            Warehouse Updated

""")

    # =====================================================
    # FOOTER
    # =====================================================

    st.divider()

    st.caption(
        "Healthcare Billing Analytics Platform | Incremental Loading Simulator"
    )