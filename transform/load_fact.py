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
print("FACT TABLE LOADING STARTED")
print("====================================\n")

# ==========================================
# READ RAW BILLING
# ==========================================

billing_df = pd.read_sql(
    "SELECT * FROM raw_billing",
    engine
)

print(f"Billing Records Found : {len(billing_df)}")

# ==========================================
# VALIDATE FOREIGN KEYS
# ==========================================

patient_keys = pd.read_sql(
    "SELECT patient_key FROM dim_patient",
    engine
)

doctor_keys = pd.read_sql(
    "SELECT doctor_key FROM dim_doctor",
    engine
)

department_keys = pd.read_sql(
    "SELECT department_key FROM dim_department",
    engine
)

date_keys = pd.read_sql(
    "SELECT date_key FROM dim_time",
    engine
)

billing_df = billing_df[
    billing_df["patient_key"].isin(patient_keys["patient_key"])
]

billing_df = billing_df[
    billing_df["doctor_key"].isin(doctor_keys["doctor_key"])
]

billing_df = billing_df[
    billing_df["department_key"].isin(department_keys["department_key"])
]

billing_df = billing_df[
    billing_df["date_key"].isin(date_keys["date_key"])
]

print(f"Valid Billing Records : {len(billing_df)}")

# ==========================================
# LOAD FACT TABLE
# ==========================================

with engine.begin() as conn:

    conn.exec_driver_sql("SET FOREIGN_KEY_CHECKS=0")
    conn.exec_driver_sql("TRUNCATE TABLE fact_billing")
    conn.exec_driver_sql("SET FOREIGN_KEY_CHECKS=1")

billing_df.to_sql(
    "fact_billing",
    engine,
    if_exists="append",
    index=False
)

print(f"\n✅ {len(billing_df)} records loaded into fact_billing")

print("\n====================================")
print("FACT TABLE LOADING COMPLETED")
print("====================================")