import pandas as pd
import os


# ==========================================
# Extract CSV File
# ==========================================

def extract_csv(file_path):
    """
    Reads a CSV file and returns a Pandas DataFrame.
    """

    try:
        df = pd.read_csv(file_path)

        print(f"✅ {os.path.basename(file_path)} loaded successfully")
        print(f"   Total Records : {len(df)}")

        return df

    except Exception as e:
        print(f"❌ Error reading {file_path}")
        print(e)
        return None


# ==========================================
# Test the Module
# ==========================================

if __name__ == "__main__":

    files = [
        "data/patient.csv",
        "data/doctor.csv",
        "data/department.csv",
        "data/time.csv",
        "data/billing.csv"
    ]

    print("\n==============================")
    print("DATA EXTRACTION STARTED")
    print("==============================\n")

    extracted_data = {}

    for file in files:
        extracted_data[file] = extract_csv(file)

    print("\n==============================")
    print("DATA EXTRACTION COMPLETED")
    print("==============================")