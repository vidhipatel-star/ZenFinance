import sqlite3
import hashlib

class Database:
    def __init__(self, db_name="zenfinance.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Admin Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)
        
        # Users Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        """)
        
        # Migration: Add 'is_active' column to users if it doesn't exist
        try:
            self.cursor.execute("ALTER TABLE users ADD COLUMN is_active INTEGER DEFAULT 1")
        except sqlite3.OperationalError:
            pass
            
        # Migration: Add 'theme_mode' column to users if it doesn't exist (Light/Dark)
        try:
            self.cursor.execute("ALTER TABLE users ADD COLUMN theme_mode TEXT DEFAULT 'Light'")
        except sqlite3.OperationalError:
            pass

        # Expenses Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL,
                category TEXT,
                date TEXT,
                note TEXT,
                user_id INTEGER,
                type TEXT DEFAULT 'Expense',
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)
        
        # Migration: Add 'type' column if it doesn't exist
        try:
            self.cursor.execute("ALTER TABLE expenses ADD COLUMN type TEXT DEFAULT 'Expense'")
        except sqlite3.OperationalError:
            # Column already exists
            pass
            
        # Budgets Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                period TEXT PRIMARY KEY,
                amount REAL,
                user_id INTEGER
            )
        """)
        # Goals Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                target REAL,
                deadline TEXT,
                user_id INTEGER
            )
        """)
        
        # Seed default admin if not exists
        self.cursor.execute("SELECT * FROM admins WHERE username = 'admin'")
        if not self.cursor.fetchone():
            self.register_admin("admin", "admin123")
            
        # Expense Categories Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS expense_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                icon TEXT NOT NULL,
                color TEXT DEFAULT '0,0,0,1',
                user_id INTEGER
            )
        """)

        # Income Categories Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS income_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                icon TEXT NOT NULL,
                color TEXT DEFAULT '0,0,0,1',
                user_id INTEGER
            )
        """)

        # Migration from old 'categories' table if it exists
        try:
            self.cursor.execute("SELECT name, icon, color, type, user_id FROM categories")
            old_cats = self.cursor.fetchall()
            for name, icon, color, cat_type, user_id in old_cats:
                table = "expense_categories" if cat_type == "Expense" else "income_categories"
                self.cursor.execute(f"INSERT OR IGNORE INTO {table} (name, icon, color, user_id) VALUES (?, ?, ?, ?)",
                                    (name, icon, color, user_id))
            # Optional: Drop old table after migration
            # self.cursor.execute("DROP TABLE categories") 
        except sqlite3.OperationalError:
            # Table 'categories' might not exist or already migrated
            pass
        
        # Seed default expense categories
        exp_defaults = [
            ("Food", "food"), ("Transport", "bus"), ("Shopping", "cart"),
            ("Health", "heart"), ("Bills", "file-document"), ("Entertainment", "movie"),
            ("Education", "school"), ("Work", "briefcase"), ("Travel", "airplane"),
            ("Others", "dots-horizontal")
        ]
        self.cursor.executemany("INSERT OR IGNORE INTO expense_categories (name, icon) VALUES (?, ?)", exp_defaults)

        # Seed default income categories
        inc_defaults = [
            ("Salary", "cash"), ("Freelance", "laptop"), ("Business", "briefcase-outline"),
            ("Gift", "gift"), ("Rental", "home-city"), ("Interest", "percent"),
            ("Investment", "trending-up"), ("Other Income", "plus-circle")
        ]
        self.cursor.executemany("INSERT OR IGNORE INTO income_categories (name, icon) VALUES (?, ?)", inc_defaults)
        
        self.conn.commit()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, username, email, password):
        try:
            hashed_pw = self.hash_password(password)
            self.cursor.execute("INSERT INTO users (username, email, password, is_active) VALUES (?, ?, ?, 1)", 
                                (username, email, hashed_pw))
            self.conn.commit()
            return True, "User registered successfully"
        except sqlite3.IntegrityError:
            return False, "Username or Email already exists"

    def authenticate_user(self, identifier, password):
        hashed_pw = self.hash_password(password)
        self.cursor.execute("SELECT * FROM users WHERE (username=? OR email=?) AND password=?", 
                            (identifier, identifier, hashed_pw))
        user = self.cursor.fetchone()
        if user:
            # Check is_active (index 4)
            if len(user) > 4 and user[4] == 0:
                 return False, "Account is blocked"
            return True, user
        else:
            return False, "Invalid credentials"
        
    def get_user_theme(self, user_id):
        try:
            self.cursor.execute("SELECT theme_mode FROM users WHERE id = ?", (user_id,))
            res = self.cursor.fetchone()
            # If res is None or res[0] is None, return valid default
            if res and res[0]:
                return res[0]
        except Exception:
            pass
        return "Light"

    def set_user_theme(self, user_id, mode):
        self.cursor.execute("UPDATE users SET theme_mode = ? WHERE id = ?", (mode, user_id))
        self.conn.commit()

    # --- Admin Methods ---
    def register_admin(self, username, password):
        try:
            hashed_pw = self.hash_password(password)
            self.cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", 
                                (username, hashed_pw))
            self.conn.commit()
            return True, "Admin registered"
        except sqlite3.IntegrityError:
            return False, "Admin already exists"

    def authenticate_admin(self, username, password):
        hashed_pw = self.hash_password(password)
        self.cursor.execute("SELECT * FROM admins WHERE username=? AND password=?", 
                            (username, hashed_pw))
        admin = self.cursor.fetchone()
        return True, admin if admin else (False, None)
        
    def get_all_users(self):
        self.cursor.execute("SELECT id, username, email, is_active FROM users")
        return self.cursor.fetchall()
        
    def get_user_details(self, user_id):
        self.cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = self.cursor.fetchone()
        if not user: return None
        
        self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE user_id = ? AND type='Expense'", (user_id,))
        total_expense = self.cursor.fetchone()[0] or 0
        
        self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE user_id = ? AND type='Income'", (user_id,))
        total_income = self.cursor.fetchone()[0] or 0
        
        self.cursor.execute("SELECT COUNT(*) FROM expenses WHERE user_id = ?", (user_id,))
        txn_count = self.cursor.fetchone()[0]
        
        return {
            "id": user[0],
            "username": user[1],
            "email": user[2],
            "is_active": user[4],
            "total_expense": total_expense,
            "total_income": total_income,
            "txn_count": txn_count
        }

    def toggle_user_status(self, user_id, current_status):
        new_status = 0 if current_status == 1 else 1
        self.cursor.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_status, user_id))
        self.conn.commit()
        return new_status
        
    def delete_user_complete(self, user_id):
        self.cursor.execute("DELETE FROM expenses WHERE user_id = ?", (user_id,))
        self.cursor.execute("DELETE FROM budgets WHERE user_id = ?", (user_id,))
        self.cursor.execute("DELETE FROM goals WHERE user_id = ?", (user_id,))
        self.cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.conn.commit()

    def get_dashboard_stats_advanced(self):
        # Total Users
        self.cursor.execute("SELECT COUNT(*) FROM users")
        total_users = self.cursor.fetchone()[0]
        
        # Active Users
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
        active_users = self.cursor.fetchone()[0]

        # Total Expense
        self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE type='Expense'")
        total_expenses = self.cursor.fetchone()[0] or 0
        
        # Total Income
        self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE type='Income'")
        total_income = self.cursor.fetchone()[0] or 0
        
        # Total Transactions
        self.cursor.execute("SELECT COUNT(*) FROM expenses")
        total_transactions = self.cursor.fetchone()[0]
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_expenses": total_expenses,
            "total_income": total_income,
            "total_transactions": total_transactions
        }
        
    def get_monthly_chart_data(self, tran_type="Expense"):
        # Last 6 months data for specific type
        self.cursor.execute(f"""
            SELECT strftime('%Y-%m', date) as month, SUM(amount) 
            FROM expenses 
            WHERE type=? 
            GROUP BY month 
            ORDER BY month DESC 
            LIMIT 6
        """, (tran_type,))
        return self.cursor.fetchall() # [(2025-05, 500), ...]

    def get_category_pie_data(self):
        self.cursor.execute("""
            SELECT category, SUM(amount) 
            FROM expenses 
            WHERE type='Expense' 
            GROUP BY category
        """)
        return self.cursor.fetchall()
        
    def get_high_expenses(self, limit=5, threshold=0):
        self.cursor.execute("""
            SELECT e.id, e.amount, e.category, e.date, u.username 
            FROM expenses e
            JOIN users u ON e.user_id = u.id
            WHERE e.type='Expense' AND e.amount > ?
            ORDER BY e.amount DESC
            LIMIT ?
        """, (threshold, limit))
        return self.cursor.fetchall()
        
    def get_all_expenses_admin(self, user_id=None, category=None, month=None, year=None):
        query = "SELECT e.*, u.username FROM expenses e JOIN users u ON e.user_id = u.id WHERE 1=1"
        params = []
        
        if user_id and user_id != "All":
            query += " AND e.user_id = ?"
            params.append(user_id)
        
        if category and category != "All":
            query += " AND e.category = ?"
            params.append(category)
            
        if month and month != "All":
            query += " AND strftime('%Y-%m', e.date) = ?"
            params.append(month)
            
        if year and year != "All":
            query += " AND strftime('%Y', e.date) = ?"
            params.append(year)
            
        query += " ORDER BY e.date DESC LIMIT 100"
        self.cursor.execute(query, tuple(params))
        return self.cursor.fetchall()

    # --- Category Management ---
    def get_categories(self, user_id=None, scope='user', tran_type='Expense'):
        """
        Fetch categories based on scope and type:
        - scope='admin': Fetch ONLY system categories (user_id IS NULL)
        - scope='user': Fetch system categories OR categories belonging to user_id
        """
        table = "expense_categories" if tran_type == 'Expense' else "income_categories"
        
        if scope == 'admin':
            self.cursor.execute(f"SELECT id, name, icon, color FROM {table} WHERE user_id IS NULL")
        elif user_id:
            self.cursor.execute(f"SELECT id, name, icon, color FROM {table} WHERE user_id IS NULL OR user_id = ?", (user_id,))
        else:
            self.cursor.execute(f"SELECT id, name, icon, color FROM {table}")
        
        # Return with a virtual type column to maintain compatibility with existing expectation of (id, name, icon, type, color)
        # Actually existing expectation was c[3] is type, c[4] is color.
        rows = self.cursor.fetchall()
        return [(r[0], r[1], r[2], tran_type, r[3]) for r in rows]
        
    def add_category(self, name, icon, color='0,0,0,1', tran_type='Expense', user_id=None):
        table = "expense_categories" if tran_type == 'Expense' else "income_categories"
        try:
            if user_id:
                self.cursor.execute(f"SELECT id FROM {table} WHERE name=? AND user_id=?", (name, user_id))
                if self.cursor.fetchone():
                    return False, "Category already exists"
                    
            self.cursor.execute(f"INSERT INTO {table} (name, icon, color, user_id) VALUES (?, ?, ?, ?)", 
                                (name, icon, color, user_id))
            self.conn.commit()
            return True, "Category added"
        except sqlite3.IntegrityError:
            return False, "Category already exists"
    
    def update_category(self, cat_id, name, icon, color, tran_type='Expense'):
        table = "expense_categories" if tran_type == 'Expense' else "income_categories"
        try:
            self.cursor.execute(f"UPDATE {table} SET name=?, icon=?, color=? WHERE id=?", 
                                (name, icon, color, cat_id))
            self.conn.commit()
            return True, "Category updated"
        except sqlite3.IntegrityError:
            return False, "Category name exists"
            
    def delete_category(self, cat_id, tran_type='Expense'):
        table = "expense_categories" if tran_type == 'Expense' else "income_categories"
        self.cursor.execute(f"DELETE FROM {table} WHERE id=?", (cat_id,))
        self.conn.commit()

    # --- Expense Methods ---
    def add_expense(self, amount, category, date, note, user_id=None, tran_type='Expense'):
        self.cursor.execute("INSERT INTO expenses (amount, category, date, note, user_id, type) VALUES (?, ?, ?, ?, ?, ?)",
                            (amount, category, date, note, user_id, tran_type))
        self.conn.commit()

    def update_expense(self, expense_id, amount, category, date, note, tran_type='Expense'):
        self.cursor.execute("UPDATE expenses SET amount=?, category=?, date=?, note=?, type=? WHERE id=?",
                            (amount, category, date, note, tran_type, expense_id))
        self.conn.commit()

    def get_expenses(self, date_filter=None, user_id=None):
        if user_id is None:
            return []
        if date_filter:
            self.cursor.execute("SELECT * FROM expenses WHERE date = ? AND user_id = ? ORDER BY id DESC", (date_filter, user_id))
        else:
            self.cursor.execute("SELECT * FROM expenses WHERE user_id = ? ORDER BY date DESC, id DESC", (user_id,))
        return self.cursor.fetchall()

    def get_filtered_expenses(self, user_id, tran_type="ALL", category="ALL", year="ALL", month="ALL", query=""):
        sql_query = "SELECT * FROM expenses WHERE user_id = ?"
        params = [user_id]
        
        if tran_type != "ALL":
            sql_query += " AND type = ?"
            params.append(tran_type)
        
        if category != "ALL":
            sql_query += " AND category = ?"
            params.append(category)
            
        if year != "ALL":
            sql_query += " AND strftime('%Y', date) = ?"
            params.append(year)

        if month != "ALL":
            # Ensure month is 2 digits for strftime matching
            m = month.zfill(2) if isinstance(month, str) and month.isdigit() else str(month).zfill(2)
            sql_query += " AND strftime('%m', date) = ?"
            params.append(m)

        if query:
            sql_query += " AND (category LIKE ? OR note LIKE ?)"
            params.append(f"%{query}%")
            params.append(f"%{query}%")
            
        sql_query += " ORDER BY date DESC, id DESC"
        self.cursor.execute(sql_query, tuple(params))
        return self.cursor.fetchall()

    def get_expenses_by_range(self, start_date, end_date, user_id):
        self.cursor.execute("SELECT * FROM expenses WHERE (date BETWEEN ? AND ?) AND user_id = ? ORDER BY date ASC", (start_date, end_date, user_id))
        return self.cursor.fetchall()

    def get_total_expenses(self, date_filter=None, user_id=None):
        if user_id is None:
            return 0
        if date_filter:
            self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE date = ? AND user_id = ? AND type='Expense'", (date_filter, user_id))
        else:
            self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE user_id = ? AND type='Expense'", (user_id,))
        res = self.cursor.fetchone()
        return res[0] if res[0] else 0

    def get_monthly_expenses(self, user_id, month, year):
        # Format month and year to match date field (YYYY-MM-DD)
        month_str = f"{year}-{month:02d}%"
        self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE date LIKE ? AND user_id = ? AND type='Expense'", (month_str, user_id))
        res = self.cursor.fetchone()
        return res[0] if res[0] else 0

    def get_total_income(self, date_filter=None, user_id=None):
        if user_id is None:
            return 0
        if date_filter:
            self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE date = ? AND user_id = ? AND type='Income'", (date_filter, user_id))
        else:
            self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE user_id = ? AND type='Income'", (user_id,))
        res = self.cursor.fetchone()
        return res[0] if res[0] else 0

    def get_monthly_income(self, user_id, month, year):
        month_str = f"{year}-{month:02d}%"
        self.cursor.execute("SELECT SUM(amount) FROM expenses WHERE date LIKE ? AND user_id = ? AND type='Income'", (month_str, user_id))
        res = self.cursor.fetchone()
        return res[0] if res[0] else 0
        
    def check_budget_status(self, user_id, month, year):
        # Returns (total_spent, budget_amount, is_exceeded)
        spent = self.get_monthly_expenses(user_id, month, year)
        period = f"{year}-{month:02d}"
        budget = self.get_budget(period, user_id)
        if budget == 0:
            # Maybe try 'Default' or generic monthly budget if specific not found?
            # For now, strict period match
            pass
        return spent, budget, (spent > budget if budget > 0 else False)

    # --- Budget Methods ---
    def set_budget(self, period, amount, user_id):
        self.cursor.execute("INSERT OR REPLACE INTO budgets (period, amount, user_id) VALUES (?, ?, ?)", (period, amount, user_id))
        self.conn.commit()

    def get_budget(self, period, user_id):
        self.cursor.execute("SELECT amount FROM budgets WHERE period = ? AND user_id = ?", (period, user_id))
        res = self.cursor.fetchone()
        return res[0] if res else 0

    # --- Goal Methods ---
    def add_goal(self, name, target, deadline):
        self.cursor.execute("INSERT INTO goals (name, target, deadline) VALUES (?, ?, ?)", (name, target, deadline))
        self.conn.commit()

    def get_goals(self, user_id):
        self.cursor.execute("SELECT * FROM goals WHERE user_id = ?", (user_id,))
        return self.cursor.fetchall()

    def delete_expense(self, expense_id):
        self.cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.conn.commit()

    def update_password(self, email, new_password):
        hashed_pw = self.hash_password(new_password)
        self.cursor.execute("UPDATE users SET password = ? WHERE email = ?", (hashed_pw, email))
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return True
        return False

    def change_admin_password(self, new_password):
        # Assuming single admin for now, or use username
        hashed_pw = self.hash_password(new_password)
        self.cursor.execute("UPDATE admins SET password = ? WHERE username = 'admin'", (hashed_pw,))
        self.conn.commit()
        return True
        
    def export_user_data(self, user_id):
        # Returns a dictionary of lists for csv export
        data = {}
        
        # Transactions
        self.cursor.execute("SELECT date, category, amount, type, note FROM expenses WHERE user_id=?", (user_id,))
        data['transactions'] = self.cursor.fetchall()
        
        # Categories (Custom)
        self.cursor.execute("SELECT name, type FROM categories WHERE user_id=?", (user_id,))
        data['categories'] = self.cursor.fetchall()
        
        return data

    def close(self):
        self.conn.close()
