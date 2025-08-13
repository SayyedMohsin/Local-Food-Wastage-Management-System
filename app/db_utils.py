# app/db_utils.py
from sqlalchemy import create_engine
import pandas as pd

engine = create_engine('sqlite:///data/food_waste.db', echo=False)

def read_table(table_name, limit=500):
    return pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT {limit}", engine)

def run_query(sql):
    return pd.read_sql_query(sql, engine)
