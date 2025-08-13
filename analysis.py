# ---------------------------------------------------------
# 📂 Local Food Wastage Management System - Full Analysis
# ---------------------------------------------------------

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Database path
db_path = r"C:\JN\Local Food Wastage Management System\data\food_waste.db"
conn = sqlite3.connect(db_path)

# ---------------------------------------------------------
# Step 1: Database Tables Check
# ---------------------------------------------------------
tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", conn)
print("📋 Tables in DB:\n", tables)

# Function to load table with lowercase columns
def load_table(name):
    df = pd.read_sql(f"SELECT * FROM {name}", conn)
    df.columns = [col.lower() for col in df.columns]
    return df

# Load all tables
providers = load_table("providers")
receivers = load_table("receivers")
food_listings = load_table("food_listings")
claims = load_table("claims")

# ---------------------------------------------------------
# Step 2: Show Sample Data
# ---------------------------------------------------------
for name, df in zip(["Providers", "Receivers", "Food Listings", "Claims"],
                    [providers, receivers, food_listings, claims]):
    print(f"\n--- {name} (Top 5 rows) ---")
    print(df.head())

# ---------------------------------------------------------
# Step 3: Missing Values Check
# ---------------------------------------------------------
print("\n🔍 Missing Values Check:")
print("Providers:\n", providers.isnull().sum())
print("Receivers:\n", receivers.isnull().sum())
print("Food Listings:\n", food_listings.isnull().sum())
print("Claims:\n", claims.isnull().sum())

# ---------------------------------------------------------
# Step 4: Analysis & Visualizations
# ---------------------------------------------------------

# 1. Listings per provider
if 'provider_id' in food_listings.columns:
    provider_listings = food_listings['provider_id'].value_counts().reset_index()
    provider_listings.columns = ['provider_id', 'total_listings']
    provider_listings = provider_listings.merge(providers, on='provider_id', how='left')

    plt.figure(figsize=(10,5))
    sns.barplot(data=provider_listings, x='name', y='total_listings', palette='viridis')
    plt.xticks(rotation=45)
    plt.title("🍽 Number of Food Listings per Provider")
    plt.show()
else:
    print("⚠ 'provider_id' column not found in food_listings")

# 2. Top claimed food items
if 'food_id' in claims.columns and 'food_id' in food_listings.columns:
    claimed_items = claims.merge(food_listings, on='food_id', how='left')
    if 'food_name' in claimed_items.columns:
        top_claims = claimed_items['food_name'].value_counts().head(10)
        plt.figure(figsize=(8,4))
        top_claims.plot(kind='bar', color='orange')
        plt.title("🏆 Top 10 Most Claimed Food Items")
        plt.ylabel("Number of Claims")
        plt.show()
    else:
        print("⚠ 'food_name' column not found for claimed items")
else:
    print("⚠ food_id mismatch between claims and food_listings")

# 3. Claims per receiver
if 'receiver_id' in claims.columns:
    receiver_claims = claims['receiver_id'].value_counts().reset_index()
    receiver_claims.columns = ['receiver_id', 'total_claims']
    receiver_claims = receiver_claims.merge(receivers, on='receiver_id', how='left')

    plt.figure(figsize=(10,5))
    sns.barplot(data=receiver_claims, x='name', y='total_claims', palette='magma')
    plt.xticks(rotation=45)
    plt.title("🤝 Claims per Receiver")
    plt.show()
else:
    print("⚠ 'receiver_id' column not found in claims")

# ---------------------------------------------------------
# Step 5: Final Summary
# ---------------------------------------------------------
print("\n📊 Observations:")
if 'total_listings' in provider_listings.columns:
    print("1. Max Listings Provider:", provider_listings.loc[provider_listings['total_listings'].idxmax(), 'name'])
if 'food_name' in locals() and len(top_claims) > 0:
    print("2. Most Claimed Food:", top_claims.index[0])
if 'total_claims' in receiver_claims.columns:
    print("3. Top Receiver:", receiver_claims.loc[receiver_claims['total_claims'].idxmax(), 'name'])

# Close DB connection
conn.close()
