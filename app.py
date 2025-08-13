# app.py
import sqlite3
import json
import time
import base64
from io import BytesIO
from flask import Flask, render_template, Response
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set(style="whitegrid")
DB_PATH = "data/food_waste.db"  # change if needed

app = Flask(__name__)

# ---------- Helper: fetch tables & columns ----------
def fetch_tables_and_columns():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    tables = {}
    columns = {}
    for t in ["providers", "receivers", "food_listings", "claims"]:
        try:
            df = pd.read_sql_query(f"SELECT * FROM {t}", conn)
            tables[t] = df.fillna("").values.tolist()  # convert rows to list
            columns[t] = list(df.columns)
        except Exception:
            tables[t] = []
            columns[t] = []
    conn.close()
    return {"data": tables, "columns": columns}

# ---------- Helper: generate charts as base64 images ----------
def fig_to_base64(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return img_b64

def generate_reports():
    """Generate a set of charts as base64 strings based on current DB."""
    conn = sqlite3.connect(DB_PATH)
    try:
        # Load dataframes
        df_listings = pd.read_sql_query("SELECT * FROM food_listings", conn)
        df_claims = pd.read_sql_query("SELECT * FROM claims", conn)
    except Exception:
        conn.close()
        return {}
    conn.close()

    charts = {}

    # Chart 1: Top cities by number of listings
    try:
        if 'location' in df_listings.columns:
            q = df_listings['location'].value_counts().head(10)
            fig, ax = plt.subplots(figsize=(6,4))
            q.plot(kind='bar', ax=ax)
            ax.set_title("Top Cities by Listings")
            ax.set_ylabel("Listings")
            charts['top_cities'] = fig_to_base64(fig)
    except Exception:
        charts['top_cities'] = None

    # Chart 2: Food types distribution
    try:
        if 'food_type' in df_listings.columns:
            q2 = df_listings['food_type'].value_counts().head(10)
            fig, ax = plt.subplots(figsize=(6,4))
            q2.plot(kind='barh', ax=ax)
            ax.set_title("Food Types Distribution")
            charts['food_types'] = fig_to_base64(fig)
    except Exception:
        charts['food_types'] = None

    # Chart 3: Claims status %
    try:
        if 'status' in df_claims.columns:
            status_pct = df_claims['status'].value_counts(normalize=True) * 100
            fig, ax = plt.subplots(figsize=(5,5))
            status_pct.plot(kind='pie', autopct='%1.1f%%', ax=ax)
            ax.set_ylabel('')
            ax.set_title("Claims Status %")
            charts['claims_status'] = fig_to_base64(fig)
    except Exception:
        charts['claims_status'] = None

    return charts

# ---------- SSE stream endpoint ----------
@app.route("/stream")
def stream():
    def event_stream():
        last_payload = None
        while True:
            payload = {}
            # fetch tables + columns
            payload.update(fetch_tables_and_columns())
            # add charts
            payload['charts'] = generate_reports()
            # convert to json (default=str to handle dates)
            text = json.dumps(payload, default=str)
            if text != last_payload:
                # SSE format: data: <json>\n\n
                yield f"data: {text}\n\n"
                last_payload = text
            time.sleep(5)  # poll interval (seconds)
    return Response(event_stream(), mimetype="text/event-stream")

# ---------- Home page ----------
@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    # threaded=True lets SSE run properly with Flask dev server for simple testing
    app.run(debug=True, threaded=True)
