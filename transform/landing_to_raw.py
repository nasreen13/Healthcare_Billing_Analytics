import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *

# ==========================================
# DATABASE CONNECTION
# ==========================================

encoded_password = quote_plus(DB_PASSWORD)

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
)

print("\n====================================")
print("LANDING TO RAW STARTED")
print("====================================")

# ==========================================
# PATIENT
# ==========================================

patient_df = pd.read_sql(
    "SELECT * FROM landing_patient",
    engine
)

patient_df["patient_name"] = patient_df["patient_name"].str.strip()
patient_df["gender"] = patient_df["gender"].str.strip()
patient_df["city"] = patient_df["city"].str.strip()

patient_df = patient_df[
    (patient_df["age"] >= 0)
    &
    (patient_df["age"] <= 120)
]

patient_df = patient_df.drop_duplicates(
    subset=["patient_id"]
)

with engine.begin() as conn:

    conn.exec_driver_sql("TRUNCATE TABLE raw_patient")

patient_df.to_sql(
    "raw_patient",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ raw_patient : {len(patient_df)} records")

# ==========================================
# DOCTOR
# ==========================================

doctor_df = pd.read_sql(
    "SELECT * FROM landing_doctor",
    engine
)

doctor_df["doctor_name"] = doctor_df["doctor_name"].str.strip()
doctor_df["specialization"] = doctor_df["specialization"].str.strip()

doctor_df = doctor_df.drop_duplicates(
    subset=["doctor_key"]
)

with engine.begin() as conn:

    conn.exec_driver_sql("TRUNCATE TABLE raw_doctor")

doctor_df.to_sql(
    "raw_doctor",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ raw_doctor : {len(doctor_df)} records")

# ==========================================
# DEPARTMENT
# ==========================================

department_df = pd.read_sql(
    "SELECT * FROM landing_department",
    engine
)

department_df["department_name"] = department_df["department_name"].str.strip()

department_df = department_df.drop_duplicates(
    subset=["department_key"]
)

with engine.begin() as conn:

    conn.exec_driver_sql("TRUNCATE TABLE raw_department")

department_df.to_sql(
    "raw_department",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ raw_department : {len(department_df)} records")

# ==========================================
# TIME
# ==========================================

time_df = pd.read_sql(
    "SELECT * FROM landing_time",
    engine
)

time_df = time_df.drop_duplicates(
    subset=["date_key"]
)

with engine.begin() as conn:

    conn.exec_driver_sql("TRUNCATE TABLE raw_time")

time_df.to_sql(
    "raw_time",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ raw_time : {len(time_df)} records")

# ==========================================
# BILLING
# ==========================================

billing_df = pd.read_sql(
    "SELECT * FROM landing_billing",
    engine
)

billing_df = billing_df[
    (billing_df["consultation_fee"] >= 0)
    &
    (billing_df["treatment_cost"] >= 0)
    &
    (billing_df["lab_cost"] >= 0)
    &
    (billing_df["total_amount"] >= 0)
]

billing_df = billing_df.drop_duplicates(
    subset=["billing_key"]
)

with engine.begin() as conn:

    conn.exec_driver_sql("TRUNCATE TABLE raw_billing")

billing_df.to_sql(
    "raw_billing",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ raw_billing : {len(billing_df)} records")

print("\n====================================")
print("LANDING TO RAW COMPLETED")
print("====================================")