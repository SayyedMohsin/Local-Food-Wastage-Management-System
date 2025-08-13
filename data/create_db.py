import os
import pandas as pd
from sqlalchemy import create_engine

# Paths
BASE_DIR = r"C:\JN\Local Food Wastage Management System"
DATA_RAW = os.path.join(BASE_DIR, "data_raw")
DB_PATH = os.path.join(BASE_DIR, "data", "food_waste.db")

# Excel files mapping to table names
files_tables = {
    "providers_data.xlsx": "providers",
    "receivers_data.xlsx": "receivers",
    "food_listings_data.xlsx": "food_listings",
    "claims_data.xlsx": "claims"
}

# Create database connection
engine = create_engine(f"sqlite:///{DB_PATH}")

# Create DB and load data
for file_name, table_name in files_tables.items():
    file_path = os.path.join(DATA_RAW, file_name)

    if not os.path.exists(file_path):
        print(f"[❌] Missing file: {file_name} (expected in {DATA_RAW})")
        continue

    try:
        df = pd.read_excel(file_path)
        df.columns = [col.strip().lower() for col in df.columns]  # Lowercase column names
        df.to_sql(table_name, con=engine, if_exists="replace", index=False)
        print(f"[✅] Loaded '{file_name}' into table '{table_name}' ({len(df)} rows)")

    except Exception as e:
        print(f"[⚠️] Error loading {file_name}: {e}")

print(f"\n[🎯] Database created at: {DB_PATH}")
