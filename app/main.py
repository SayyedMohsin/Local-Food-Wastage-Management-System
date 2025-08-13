# app/main.py
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('sqlite:///data/food_waste.db', echo=False)

st.set_page_config(layout="wide", page_title="Local Food Wastage Management System")
st.title("Local Food Wastage Management System")

menu = st.sidebar.selectbox("Menu", ["Dashboard","Providers","Listings","Claims","Reports"])

if menu == "Dashboard":
    st.header("Dashboard")
    total_listings = pd.read_sql_query("SELECT COUNT(*) as cnt FROM listings", engine).iloc[0,0]
    total_providers = pd.read_sql_query("SELECT COUNT(*) as cnt FROM providers", engine).iloc[0,0]
    total_receivers = pd.read_sql_query("SELECT COUNT(*) as cnt FROM receivers", engine).iloc[0,0]
    total_claims = pd.read_sql_query("SELECT COUNT(*) as cnt FROM claims", engine).iloc[0,0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Listings", total_listings)
    c2.metric("Providers", total_providers)
    c3.metric("Receivers", total_receivers)
    c4.metric("Claims", total_claims)
    st.subheader("Top Cities by Listings")
    city_df = pd.read_sql_query("SELECT location as city, COUNT(*) as listings_count FROM listings GROUP BY location ORDER BY listings_count DESC LIMIT 10;", engine)
    st.bar_chart(city_df.set_index('city'))

elif menu == "Providers":
    st.header("Providers")
    prov = pd.read_sql_query("SELECT * FROM providers", engine)
    st.dataframe(prov)
    with st.expander("Add Provider"):
        with st.form("add_provider"):
            name = st.text_input("Name")
            ptype = st.text_input("Type")
            address = st.text_input("Address")
            city = st.text_input("City")
            contact = st.text_input("Contact")
            submitted = st.form_submit_button("Submit")
            if submitted:
                engine.execute("INSERT INTO providers (name, type, address, city, contact) VALUES (?, ?, ?, ?, ?)", (name, ptype, address, city, contact))
                st.success("Provider added. Refresh page.")

elif menu == "Listings":
    st.header("Listings")
    lst = pd.read_sql_query("SELECT * FROM listings", engine)
    st.dataframe(lst)
    with st.expander("Add Listing"):
        with st.form("add_listing"):
            food_name = st.text_input("Food name")
            qty = st.number_input("Quantity", min_value=1, value=1)
            expiry = st.date_input("Expiry date")
            provider_id = st.text_input("Provider ID")
            location = st.text_input("Location")
            food_type = st.selectbox("Food Type", ["Vegetarian","Non-Vegetarian","Vegan","Other"])
            meal_type = st.selectbox("Meal Type", ["Breakfast","Lunch","Dinner","Snacks","Other"])
            submitted = st.form_submit_button("Submit")
            if submitted:
                engine.execute("INSERT INTO listings (food_name, quantity, expiry_date, provider_id, provider_type, location, food_type, meal_type) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                               (food_name, qty, expiry, provider_id, '', location, food_type, meal_type))
                st.success("Listing added. Refresh page.")

elif menu == "Claims":
    st.header("Claims")
    cl = pd.read_sql_query("SELECT * FROM claims", engine)
    st.dataframe(cl)
    with st.expander("Add Claim"):
        with st.form("add_claim"):
            food_id = st.text_input("Food ID")
            receiver_id = st.text_input("Receiver ID")
            submitted = st.form_submit_button("Submit Claim")
            if submitted:
                engine.execute("INSERT INTO claims (food_id, receiver_id, status, timestamp) VALUES (?, ?, 'Pending', datetime('now'))", (food_id, receiver_id))
                st.success("Claim submitted.")

elif menu == "Reports":
    st.header("Reports (Selected queries)")
    qopt = st.selectbox("Select report", ["Providers by City","Top Providers by Donations","Top Claimed Items","Claim Status Percentage"])
    if qopt == "Providers by City":
        df = pd.read_sql_query("SELECT city, COUNT(*) as num_providers FROM providers GROUP BY city ORDER BY num_providers DESC LIMIT 20;", engine)
        st.bar_chart(df.set_index('city'))
        st.dataframe(df)
    elif qopt == "Top Providers by Donations":
        df = pd.read_sql_query("SELECT p.name, SUM(f.quantity) as total_donated FROM providers p JOIN listings f ON p.provider_id=f.provider_id GROUP BY p.provider_id ORDER BY total_donated DESC LIMIT 20;", engine)
        st.dataframe(df)
    elif qopt == "Top Claimed Items":
        df = pd.read_sql_query("SELECT f.food_id, f.food_name, COUNT(c.claim_id) as claim_count FROM listings f JOIN claims c ON f.food_id=c.food_id GROUP BY f.food_id ORDER BY claim_count DESC LIMIT 20;", engine)
        st.dataframe(df)
    else:
        df = pd.read_sql_query("SELECT status, COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims) as pct FROM claims GROUP BY status;", engine)
        st.dataframe(df)
