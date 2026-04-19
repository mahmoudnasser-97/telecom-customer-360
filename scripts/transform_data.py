import pandas as pd
import sqlite3
from datetime import datetime

#Step 1: We will load the raw data from our CSV
print("Starting ETL process... Loading from CSV")
crm_df = pd.read_csv('../data/crm_data.csv')
billing_df = pd.read_csv('../data/billing_data.csv')

#Step 2, We will connect to a local database
conn = sqlite3.connect('telecom_dw.db')
cursor = conn.cursor()

#Step 3, we clear old tables if they exist
cursor.execute("DROP TABLE IF EXISTS dim_customers")
cursor.execute("DROP TABLE IF EXISTS fact_billing")

# then we recreate tables based on our design
cursor.execute("""
CREATE TABLE dim_customers (
    customer_key INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT,
    name TEXT,
    plan_name TEXT,
    status TEXT,
    start_date DATE,
    end_date DATE,
    is_current BOOLEAN
)
""")

cursor.execute("""
CREATE TABLE fact_billing (
    bill_id TEXT PRIMARY KEY,
    customer_key INTEGER,
    amount REAL,
    bill_date DATE
)
""")

#Step 4: Transforming and Loading Dimensions, SCD type 2
print("Transforming dimensions...")
for index, row in crm_df.iterrows():
    cursor.execute("""
    INSERT INTO dim_customers (customer_id, name, plan_name, status, start_date, end_date, is_current)
    VALUES (?, ?, ?, ?, ?, '9999-12-31', 1)
    """, (row['customer_id'], row['name'], row['plan_name'], row['status'], row['updated_at']))

# step 5, Transforming and Loading Facts
print("Linking facts to dimensions...")
conn.commit()

for index, row in billing_df.iterrows():
    cursor.execute("SELECT customer_key FROM dim_customers WHERE customer_id = ?", (row['customer_id'],))
    cust_key = cursor.fetchone()[0]
    
    cursor.execute("""
    INSERT INTO fact_billing (bill_id, customer_key, amount, bill_date)
    VALUES (?, ?, ?, ?)
    """, (row['bill_id'], cust_key, row['amount'], row['bill_date']))

conn.commit()
print("ETL Successful! Telecom Data Warehouse is ready.")
conn.close()