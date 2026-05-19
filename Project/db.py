import sqlite3
from tabulate import tabulate

# 1️⃣ Connect to database
conn = sqlite3.connect("zenfinance.db")
cursor = conn.cursor()

# 2️⃣ List of tables to show
tables = ["users", "expenses", "budgets", "goals"]

# 3️⃣ Loop through each table
for table_name in tables:
    print(f"\n=== Table: {table_name} ===")
    
    # Get column names
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns_info = cursor.fetchall()
    columns = [col[1] for col in columns_info]
    
    # Get all data
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    
    if rows:
        print(tabulate(rows, headers=columns, tablefmt="grid"))
    else:
        print("  (No data available)")

# 4️⃣ Close connection
conn.close()
