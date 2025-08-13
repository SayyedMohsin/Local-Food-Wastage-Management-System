-- create_tables.sql (SQLite)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS providers (
  provider_id INTEGER PRIMARY KEY,
  name TEXT,
  type TEXT,
  address TEXT,
  city TEXT,
  contact TEXT
);

CREATE TABLE IF NOT EXISTS receivers (
  receiver_id INTEGER PRIMARY KEY,
  name TEXT,
  type TEXT,
  city TEXT,
  contact TEXT
);

CREATE TABLE IF NOT EXISTS listings (
  food_id INTEGER PRIMARY KEY,
  food_name TEXT,
  quantity INTEGER,
  expiry_date DATE,
  provider_id INTEGER,
  provider_type TEXT,
  location TEXT,
  food_type TEXT,
  meal_type TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(provider_id) REFERENCES providers(provider_id)
);

CREATE TABLE IF NOT EXISTS claims (
  claim_id INTEGER PRIMARY KEY,
  food_id INTEGER,
  receiver_id INTEGER,
  status TEXT,
  timestamp DATETIME,
  FOREIGN KEY(food_id) REFERENCES listings(food_id),
  FOREIGN KEY(receiver_id) REFERENCES receivers(receiver_id)
);
