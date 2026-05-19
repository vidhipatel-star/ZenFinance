from database import Database
import os

def test_admin_features():
    print("--- Starting Admin Expanded Features Verification ---")
    db = Database()
    
    # 1. Test Admin Auth
    print("\n[1] Testing Admin Authentication...")
    success, admin = db.authenticate_admin("admin", "admin123")
    if success:
        print("PASS: Admin authenticated.")
    else:
        print("FAIL: Admin authentication failed.")
        
    # 2. Test Dashboard Stats
    print("\n[2] Testing Dashboard Stats...")
    stats = db.get_dashboard_stats_advanced()
    print(f"Stats: {stats}")
    if "total_users" in stats and "total_expenses" in stats:
        print("PASS: Dashboard stats retrieved.")
    else:
        print("FAIL: Stats keys missing.")
        
    # 3. Test Categories
    print("\n[3] Testing Category Management...")
    initial_cats = len(db.get_categories())
    print(f"Initial Categories: {initial_cats}")
    
    db.add_category("TestCat", "test-icon", "Expense")
    new_cats = len(db.get_categories())
    
    if new_cats == initial_cats + 1:
        print("PASS: Category added.")
    else:
        print("FAIL: Category add failed.")
        
    # Find and delete
    cats = db.get_categories()
    test_cat_id = None
    for c in cats:
        if c[1] == "TestCat":
            test_cat_id = c[0]
            break
            
    if test_cat_id:
        db.delete_category(test_cat_id)
        final_cats = len(db.get_categories())
        if final_cats == initial_cats:
             print("PASS: Category deleted.")
        else:
             print("FAIL: Category delete failed.")
             
    # 4. Test User Details & Delete
    print("\n[4] Testing User Details...")
    # Register temp user
    db.cursor.execute("DELETE FROM users WHERE username='temp_admin_test'")
    db.conn.commit()
    
    db.register_user("temp_admin_test", "temp@test.com", "pass")
    user = db.cursor.execute("SELECT id FROM users WHERE username='temp_admin_test'").fetchone()
    user_id = user[0]
    
    details = db.get_user_details(user_id)
    if details and details['username'] == "temp_admin_test":
        print("PASS: User details retrieved.")
    else:
        print("FAIL: User details missing.")
        
    # Delete Cascade
    db.delete_user_complete(user_id)
    check = db.cursor.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if not check:
        print("PASS: User deleted completely.")
    else:
        print("FAIL: User delete failed.")

    db.close()
    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    test_admin_features()
