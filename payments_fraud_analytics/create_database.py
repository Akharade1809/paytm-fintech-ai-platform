import sqlite3
import pandas as pd

DB_NAME = "database/paytm_payments.db"

# Load CSV files
merchants = pd.read_csv("data/merchants.csv")
users = pd.read_csv("data/users.csv")
transactions = pd.read_csv("data/ledger.csv")

# Connect to SQLite
conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

# Create normalized tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS merchants (
    merchant_id INTEGER PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    category TEXT NOT NULL,
    region TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    signup_date TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    merchant_id INTEGER NOT NULL,
    transaction_time TEXT NOT NULL,
    amount_inr INTEGER NOT NULL,
    payment_method TEXT NOT NULL,
    status TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id)
)
""")

# Insert data
merchants.to_sql("merchants", conn, if_exists="append", index=False)
users.to_sql("users", conn, if_exists="append", index=False)
transactions.to_sql("transactions", conn, if_exists="append", index=False)

conn.commit()

# Verify row counts
for table in ["merchants", "users", "transactions"]:
    count = cursor.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]
    print(f"{table}: {count}")

conn.close()