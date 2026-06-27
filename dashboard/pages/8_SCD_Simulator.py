import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="SCD Simulator",
    page_icon="🔄",
    layout="wide"
)

# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

.main-title{
    font-size:38px;
    font-weight:bold;
    color:#0E76A8;
}

.section{
    background:#f8f9fa;
    padding:20px;
    border-radius:10px;
    border:1px solid #dddddd;
    margin-bottom:20px;
}

.small-title{
    font-size:22px;
    font-weight:bold;
    color:#0E76A8;
}

.highlight{
    color:green;
    font-weight:bold;
}

</style>
""", unsafe_allow_html=True)

# ==========================================================
# DATABASE CONNECTION
# ==========================================================

encoded_password = quote_plus(DB_PASSWORD)

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
)

# ==========================================================
# FUNCTIONS
# ==========================================================

@st.cache_data
def load_patients():

    query = """
    SELECT *
    FROM dim_patient
    WHERE is_current='Y'
    ORDER BY patient_id
    """

    return pd.read_sql(query, engine)

patients = load_patients()

# ==========================================================
# HEADER
# ==========================================================

st.markdown(
    "<div class='main-title'>🔄 Slowly Changing Dimension Simulator</div>",
    unsafe_allow_html=True
)

st.write("""
This simulator demonstrates how an ETL process automatically decides
whether a record should be treated as:

- SCD Type 1
- SCD Type 2
- No Change

without modifying the actual warehouse tables.
""")

st.divider()

# ==========================================================
# PATIENT SELECTION
# ==========================================================

patient_display = [
    f"{row.patient_id} - {row.patient_name}"
    for _, row in patients.iterrows()
]

selected = st.selectbox(
    "👤 Select Patient",
    patient_display
)

selected_id = selected.split(" - ")[0]

record = patients[
    patients["patient_id"] == selected_id
].iloc[0]

# ==========================================================
# CURRENT RECORD
# ==========================================================

st.subheader("Current Warehouse Record")

c1, c2 = st.columns(2)

with c1:

    st.text_input(
        "Patient ID",
        record.patient_id,
        disabled=True
    )

    st.text_input(
        "Patient Name",
        record.patient_name,
        disabled=True
    )

    st.text_input(
        "Gender",
        record.gender,
        disabled=True
    )

with c2:

    st.text_input(
        "Age",
        str(record.age),
        disabled=True
    )

    st.text_input(
        "City",
        record.city,
        disabled=True
    )

    st.text_input(
        "Current Flag",
        record.is_current,
        disabled=True
    )

st.divider()

# ==========================================================
# EDIT FORM
# ==========================================================

st.subheader("Modify Record")

with st.form("edit_form"):

    new_name = st.text_input(
        "Patient Name",
        record.patient_name
    )

    gender_options = ["Male", "Female"]

    if record.gender not in gender_options:
        gender_options.append(record.gender)

    new_gender = st.selectbox(
        "Gender",
        gender_options,
        index=gender_options.index(record.gender)
    )

    new_age = st.number_input(
        "Age",
        min_value=0,
        max_value=120,
        value=int(record.age)
    )

    city_list = [
        "Chennai",
        "Bangalore",
        "Hyderabad",
        "Mumbai",
        "Delhi",
        "Pune",
        "Kolkata"
    ]

    if record.city not in city_list:
        city_list.append(record.city)

    new_city = st.selectbox(
        "City",
        city_list,
        index=city_list.index(record.city)
    )

    simulate = st.form_submit_button(
        "🚀 Simulate ETL Decision"
    )

# ==========================================================
# SESSION STATE
# ==========================================================

if simulate:

    st.session_state["original"] = record.to_dict()

    st.session_state["modified"] = {

        "patient_id": record.patient_id,

        "patient_name": new_name,

        "gender": new_gender,

        "age": new_age,

        "city": new_city
    }

    st.success("Values captured successfully. Running ETL simulation...")

    # ==========================================================
# PART 2 - ETL DECISION ENGINE
# ==========================================================

if "original" in st.session_state and "modified" in st.session_state:

    original = st.session_state["original"]
    modified = st.session_state["modified"]

    st.divider()
    st.subheader("🤖 ETL Decision Engine")

    changed_fields = []

    # -----------------------------
    # Compare each field
    # -----------------------------

    if original["patient_name"] != modified["patient_name"]:
        changed_fields.append("patient_name")

    if original["gender"] != modified["gender"]:
        changed_fields.append("gender")

    if int(original["age"]) != int(modified["age"]):
        changed_fields.append("age")

    if original["city"] != modified["city"]:
        changed_fields.append("city")

    # -----------------------------
    # Determine SCD Type
    # -----------------------------

    scd_type = "NO CHANGE"

    if len(changed_fields) == 0:

        scd_type = "NO CHANGE"

    elif "city" in changed_fields:

        scd_type = "SCD TYPE 2"

    else:

        scd_type = "SCD TYPE 1"

    # Store for next sections

    st.session_state["changed_fields"] = changed_fields
    st.session_state["scd_type"] = scd_type

    # -----------------------------
    # Decision Summary
    # -----------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.info(f"""
Business Key

✅ Found

Patient ID

{original['patient_id']}
""")

    with col2:

        if scd_type == "NO CHANGE":

            st.success("""
Decision

NO CHANGE

No ETL action required.
""")

        elif scd_type == "SCD TYPE 1":

            st.warning("""
Decision

SCD TYPE 1

Overwrite Existing Record
""")

        else:

            st.error("""
Decision

SCD TYPE 2

Preserve History
Create New Version
""")

    # -----------------------------
    # Changed Fields
    # -----------------------------

    st.subheader("📋 Changed Fields")

    if len(changed_fields) == 0:

        st.success("No fields were modified.")

    else:

        df_changes = pd.DataFrame({

            "Field": changed_fields,

            "Old Value": [

                original[f] for f in changed_fields

            ],

            "New Value": [

                modified[f] for f in changed_fields

            ]

        })

        st.dataframe(
            df_changes,
            use_container_width=True,
            hide_index=True
        )

    # -----------------------------
    # ETL Decision Tree
    # -----------------------------

    st.subheader("🌳 ETL Decision Tree")

    if scd_type == "NO CHANGE":

        st.code("""
Business Key Found

↓

Compare Attributes

↓

No Difference

↓

NO ACTION
""")

    elif scd_type == "SCD TYPE 1":

        st.code("""
Business Key Found

↓

Compare Attributes

↓

Historical Attribute Changed?

NO

↓

Type 1 Attribute Changed

↓

UPDATE EXISTING ROW
""")

    else:

        st.code("""
Business Key Found

↓

Compare Attributes

↓

Historical Attribute Changed?

YES

↓

Expire Old Record

↓

Insert New Record
""")

    # -----------------------------
    # Explanation
    # -----------------------------

    st.subheader("📖 ETL Explanation")

    if scd_type == "NO CHANGE":

        st.info("""
The incoming record is identical to the current warehouse record.

The ETL process skips this record because no attributes changed.

Result:
• No UPDATE
• No INSERT
""")

    elif scd_type == "SCD TYPE 1":

        st.warning("""
A non-historical attribute changed.

Examples:
• Name
• Gender
• Age

The warehouse overwrites the existing record.

History is NOT maintained.
""")

    else:

        st.error("""
A historical attribute changed.

City is treated as a historical attribute.

The warehouse expires the old record
and inserts a new version.

History IS maintained.
""")
        
# ==========================================================
# PART 3 - BEFORE / AFTER COMPARISON
# ==========================================================

if (
    "original" in st.session_state
    and "modified" in st.session_state
    and "scd_type" in st.session_state
):

    original = st.session_state["original"]
    modified = st.session_state["modified"]
    changed_fields = st.session_state["changed_fields"]
    scd_type = st.session_state["scd_type"]

    st.divider()
    st.subheader("📊 Before vs After Comparison")

    before_df = pd.DataFrame({
        "Field": [
            "Patient ID",
            "Patient Name",
            "Gender",
            "Age",
            "City"
        ],
        "Value": [
            original["patient_id"],
            original["patient_name"],
            original["gender"],
            original["age"],
            original["city"]
        ]
    })

    after_df = pd.DataFrame({
        "Field": [
            "Patient ID",
            "Patient Name",
            "Gender",
            "Age",
            "City"
        ],
        "Value": [
            modified["patient_id"],
            modified["patient_name"],
            modified["gender"],
            modified["age"],
            modified["city"]
        ]
    })

    def highlight_after(row):

        field_map = {
            "Patient Name": "patient_name",
            "Gender": "gender",
            "Age": "age",
            "City": "city"
        }

        key = field_map.get(row["Field"])

        if key in changed_fields:
            return [
                "",
                "background-color:#90EE90;font-weight:bold;"
            ]

        return ["", ""]

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### 🟦 Before")

        st.dataframe(
            before_df,
            use_container_width=True,
            hide_index=True
        )

    with col2:

        st.markdown("### 🟩 After")

        st.dataframe(
            after_df.style.apply(
                highlight_after,
                axis=1
            ),
            use_container_width=True,
            hide_index=True
        )

# ==========================================================
# GENERATED SQL
# ==========================================================

    st.divider()
    st.subheader("💻 SQL Generated By ETL")

    if scd_type == "NO CHANGE":

        st.code(
            "-- No SQL executed.\n-- Record skipped.",
            language="sql"
        )

    elif scd_type == "SCD TYPE 1":

        sql = f"""
UPDATE dim_patient
SET
    patient_name = '{modified["patient_name"]}',
    gender = '{modified["gender"]}',
    age = {modified["age"]}
WHERE patient_id = '{modified["patient_id"]}'
AND is_current='Y';
"""

        st.code(sql, language="sql")

    else:

        sql = f"""
-- Expire Existing Record

UPDATE dim_patient
SET
    end_date = CURDATE(),
    is_current='N'
WHERE patient_id='{modified["patient_id"]}'
AND is_current='Y';

-- Insert New Version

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
'{modified["patient_id"]}',
'{modified["patient_name"]}',
'{modified["gender"]}',
{modified["age"]},
'{modified["city"]}',
CURDATE(),
NULL,
'Y'
);
"""

        st.code(sql, language="sql")

# ==========================================================
# LEARNING SUMMARY
# ==========================================================

    st.divider()
    st.subheader("📘 Learning Summary")

    if scd_type == "NO CHANGE":

        summary = pd.DataFrame({

            "Property":[
                "Business Key Found",
                "Changed Columns",
                "History Preserved",
                "Rows Updated",
                "Rows Inserted",
                "ETL Action"
            ],

            "Value":[
                "Yes",
                "None",
                "-",
                "0",
                "0",
                "Skip Record"
            ]

        })

    elif scd_type == "SCD TYPE 1":

        summary = pd.DataFrame({

            "Property":[
                "Business Key Found",
                "Changed Columns",
                "History Preserved",
                "Rows Updated",
                "Rows Inserted",
                "Technique"
            ],

            "Value":[
                "Yes",
                ", ".join(changed_fields),
                "No",
                "1",
                "0",
                "SCD Type 1"
            ]

        })

    else:

        summary = pd.DataFrame({

            "Property":[
                "Business Key Found",
                "Changed Columns",
                "History Preserved",
                "Rows Updated",
                "Rows Inserted",
                "Technique"
            ],

            "Value":[
                "Yes",
                ", ".join(changed_fields),
                "Yes",
                "1",
                "1",
                "SCD Type 2"
            ]

        })

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

# ==========================================================
# TYPE COMPARISON
# ==========================================================

    st.divider()
    st.subheader("📚 SCD Type Comparison")

    compare = pd.DataFrame({

        "Feature":[
            "History Maintained",
            "Update Existing Row",
            "Insert New Row",
            "Typical Usage"
        ],

        "Type 1":[
            "❌ No",
            "✅ Yes",
            "❌ No",
            "Correct mistakes"
        ],

        "Type 2":[
            "✅ Yes",
            "✅ Expire Row",
            "✅ Yes",
            "Track history"
        ]

    })

    st.dataframe(
        compare,
        use_container_width=True,
        hide_index=True
    )

    st.success(
        f"ETL Decision Completed Successfully : {scd_type}"
    )

# ==========================================================
# PART 4 - TIMELINE, ETL LOG & FINAL DASHBOARD
# ==========================================================

if (
    "original" in st.session_state
    and "modified" in st.session_state
    and "scd_type" in st.session_state
):

    original = st.session_state["original"]
    modified = st.session_state["modified"]
    scd_type = st.session_state["scd_type"]
    changed_fields = st.session_state["changed_fields"]

    st.divider()

    # ======================================================
    # ETL TIMELINE
    # ======================================================

    st.subheader("🕒 ETL Timeline")

    if scd_type == "NO CHANGE":

        timeline = pd.DataFrame({

            "Step":[
                "Read Source Record",
                "Find Business Key",
                "Compare Attributes",
                "No Changes",
                "Skip Record"
            ],

            "Status":[
                "✔",
                "✔",
                "✔",
                "✔",
                "✔"
            ]

        })

    elif scd_type == "SCD TYPE 1":

        timeline = pd.DataFrame({

            "Step":[
                "Read Source Record",
                "Business Key Found",
                "Compare Attributes",
                "Generate UPDATE",
                "Overwrite Existing Row"
            ],

            "Status":[
                "✔",
                "✔",
                "✔",
                "✔",
                "✔"
            ]

        })

    else:

        timeline = pd.DataFrame({

            "Step":[
                "Read Source Record",
                "Business Key Found",
                "Compare Historical Attributes",
                "Expire Current Record",
                "Insert New Version"
            ],

            "Status":[
                "✔",
                "✔",
                "✔",
                "✔",
                "✔"
            ]

        })

    st.dataframe(
        timeline,
        use_container_width=True,
        hide_index=True
    )

    # ======================================================
    # ETL EXECUTION LOG
    # ======================================================

    st.divider()

    st.subheader("📜 Simulated ETL Execution Log")

    logs = []

    logs.append("09:15:01  Reading Source Record...")
    logs.append("09:15:02  Business Key Found.")
    logs.append("09:15:03  Comparing Current Warehouse Record.")

    if scd_type == "NO CHANGE":

        logs.append("09:15:04  No Difference Found.")
        logs.append("09:15:05  Record Skipped.")

    elif scd_type == "SCD TYPE 1":

        logs.append("09:15:04  Non-Historical Attribute Changed.")
        logs.append("09:15:05  Generating UPDATE Statement.")
        logs.append("09:15:06  Updating Existing Record.")
        logs.append("09:15:07  ETL Completed Successfully.")

    else:

        logs.append("09:15:04  Historical Attribute Changed.")
        logs.append("09:15:05  Expiring Current Record.")
        logs.append("09:15:06  Inserting New Version.")
        logs.append("09:15:07  ETL Completed Successfully.")

    for log in logs:
        st.code(log)

    # ======================================================
    # ETL PROGRESS
    # ======================================================

    st.divider()

    st.subheader("⚙ ETL Progress")

    progress = st.progress(0)

    progress.progress(20)
    progress.progress(40)
    progress.progress(60)
    progress.progress(80)
    progress.progress(100)

    st.success("ETL Simulation Completed")

    # ======================================================
    # ETL DECISION FLOW
    # ======================================================

    st.divider()

    st.subheader("🌳 ETL Decision Flow")

    if scd_type == "NO CHANGE":

        st.info("""
Business Key Found

↓

Compare Record

↓

No Change

↓

Skip Record
""")

    elif scd_type == "SCD TYPE 1":

        st.warning("""
Business Key Found

↓

Compare Record

↓

Historical Attribute Changed?

NO

↓

Overwrite Existing Row

↓

SCD TYPE 1
""")

    else:

        st.error("""
Business Key Found

↓

Compare Record

↓

Historical Attribute Changed?

YES

↓

Expire Old Record

↓

Insert New Record

↓

SCD TYPE 2
""")

    # ======================================================
    # FINAL RESULT
    # ======================================================

    st.divider()

    st.subheader("🎯 Final ETL Result")

    if scd_type == "NO CHANGE":

        st.success("""
Result

No changes detected.

No SQL executed.

Warehouse remains unchanged.
""")

    elif scd_type == "SCD TYPE 1":

        st.success("""
Result

Existing warehouse record updated.

History not preserved.

Exactly one UPDATE executed.
""")

    else:

        st.success("""
Result

Old record expired.

New version inserted.

History preserved.

One UPDATE + One INSERT executed.
""")

    # ======================================================
    # BEST PRACTICE
    # ======================================================

    st.divider()

    st.subheader("💡 ETL Best Practice")

    if scd_type == "NO CHANGE":

        st.info("""
When nothing changes, ETL should skip the record.

Benefits:

✔ Faster execution

✔ Less logging

✔ Better warehouse performance
""")

    elif scd_type == "SCD TYPE 1":

        st.info("""
Use Type 1 when correcting data.

Examples

• Name correction

• Gender correction

• Age correction

History is not required.
""")

    else:

        st.info("""
Use Type 2 for historical tracking.

Examples

• City

• Address

• Department

History is preserved.
""")

    # ======================================================
    # FOOTER
    # ======================================================

    st.divider()

    st.caption(
        "Healthcare Billing Analytics Platform | Interactive SCD Simulator"
    )