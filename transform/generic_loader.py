import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

from config.db_config import *
from transform.extract_data import extract_csv

# ==========================================
# DATABASE CONNECTION
# ==========================================

encoded_password = quote_plus(DB_PASSWORD)

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
)

# ==========================================
# GENERIC LOADER
# ==========================================

def load_to_table(df, table_name):
    """
    Truncate the landing table and load fresh data.
    """

    try:

        with engine.begin() as conn:

            conn.exec_driver_sql("SET FOREIGN_KEY_CHECKS=0")
            conn.exec_driver_sql(f"TRUNCATE TABLE {table_name}")
            conn.exec_driver_sql("SET FOREIGN_KEY_CHECKS=1")

        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="append",
            index=False
        )

        print(f"✅ {len(df)} records loaded into {table_name}")

    except Exception as e:

        print(f"❌ Error loading {table_name}")

        print(e)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print("\n====================================")
    print("LANDING LAYER LOADING STARTED")
    print("====================================\n")

    datasets = {

        "landing_patient": "data/patient.csv",

        "landing_doctor": "data/doctor.csv",

        "landing_department": "data/department.csv",

        "landing_time": "data/time.csv",

        "landing_billing": "data/billing.csv"

    }

    for table_name, file_path in datasets.items():

        print(f"\nLoading {table_name}...")

        df = extract_csv(file_path)

        if df is not None:

            load_to_table(df, table_name)

    print("\n====================================")
    print("LANDING LAYER LOADING COMPLETED")
    print("====================================")