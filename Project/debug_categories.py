import sqlite3
import os

db_path = "zenfinance.db"
if not os.path.exists(db_path):
    print("Database not found!")
else:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    print("--- Expense Categories ---")
    try:
        c.execute("SELECT * FROM expense_categories")
        rows = c.fetchall()
        for r in rows: print(r)
    except Exception as e:
        print("Error:", e)
        
    print("\n--- Income Categories ---")
    try:
        c.execute("SELECT * FROM income_categories")
        rows = c.fetchall()
        for r in rows: print(r)
    except Exception as e:
        print("Error:", e)
        
    conn.close()
