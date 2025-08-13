# Final Report — Local Food Wastage Management System

## 1. Project summary (सार)
(यहाँ project की purpose और short summary लिखें)

## 2. Dataset
- Providers: providers_cleaned.csv
- Receivers: receivers_cleaned.csv
- Listings: listings_cleaned.csv
- Claims: claims_cleaned.csv

## 3. Key Findings (नोटबुक में charts देखें)
- Top cities by listings: ...
- Top food types: ...
- Claim status distribution: ...

## 4. How to run (Local)
1. Clone project folder
2. Create virtual env: `python -m venv venv && source venv/bin/activate` (Windows: `venv\\Scripts\\activate`)
3. Install: `pip install -r requirements.txt`
4. Put raw Excel files in `local_food_project/data_raw/`
5. Run: `python create_db.py` → creates `data/food_waste.db`
6. Start notebook: `jupyter notebook notebooks/LocalFood_EDA.ipynb`
7. Start streamlit: `streamlit run app/main.py` (project root)

## 5. Next steps & improvements
- Authentication, geolocation, SMS/email notifications, production DB (Postgres), deploy on Streamlit Cloud.
