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
print("DIMENSION LOADING STARTED")
print("====================================\n")

with engine.begin() as conn:

    # =====================================
    # TRUNCATE DIMENSION TABLES
    # =====================================

    conn.exec_driver_sql("SET FOREIGN_KEY_CHECKS=0")

    conn.exec_driver_sql("TRUNCATE TABLE dim_patient")
    conn.exec_driver_sql("TRUNCATE TABLE dim_doctor")
    conn.exec_driver_sql("TRUNCATE TABLE dim_department")
    conn.exec_driver_sql("TRUNCATE TABLE dim_time")

    conn.exec_driver_sql("SET FOREIGN_KEY_CHECKS=1")

# ==========================================
# LOAD DIM_PATIENT
# ==========================================

patient_df = pd.read_sql(
    "SELECT * FROM raw_patient",
    engine
)

patient_df.to_sql(
    "dim_patient",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ dim_patient : {len(patient_df)} records loaded")

# ==========================================
# LOAD DIM_DOCTOR
# ==========================================

doctor_df = pd.read_sql(
    "SELECT * FROM raw_doctor",
    engine
)

doctor_df.to_sql(
    "dim_doctor",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ dim_doctor : {len(doctor_df)} records loaded")

# ==========================================
# LOAD DIM_DEPARTMENT
# ==========================================

department_df = pd.read_sql(
    "SELECT * FROM raw_department",
    engine
)

department_df.to_sql(
    "dim_department",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ dim_department : {len(department_df)} records loaded")

# ==========================================
# LOAD DIM_TIME
# ==========================================

time_df = pd.read_sql(
    "SELECT * FROM raw_time",
    engine
)

time_df.to_sql(
    "dim_time",
    engine,
    if_exists="append",
    index=False
)

print(f"✅ dim_time : {len(time_df)} records loaded")

print("\n====================================")
print("DIMENSION LOADING COMPLETED")
print("====================================")