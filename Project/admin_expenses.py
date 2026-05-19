from kivymd.uix.screen import MDScreen
from kivymd.uix.list import MDListItem
from kivy.properties import StringProperty
from database import Database
from kivymd.app import MDApp
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.dialog import MDDialog, MDDialogHeadlineText, MDDialogButtonContainer
from kivymd.uix.textfield import MDTextField, MDTextFieldHintText
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.boxlayout import MDBoxLayout
import csv
import os
from kivy.metrics import dp

class AdminExpenseItem(MDListItem):
    icon = StringProperty("cash")
    category = StringProperty()
    amount = StringProperty()
    date = StringProperty()
    user = StringProperty()
    note = StringProperty()
    expense_id = StringProperty()
    
    def get_expense_data(self):
        return {
            "id": self.expense_id,
            "category": self.category,
            "amount": self.amount.replace("$", ""),
            "date": self.date,
            "note": self.note,
            "user": self.user, # Username
            "icon": self.icon
        }

class AdminExpensesScreen(MDScreen):
    filter_user = "All"
    filter_cat = "All"
    filter_month = "All"
    filter_year = "All"
    dialog = None

    def on_enter(self):
        self.load_expenses()

    def load_expenses(self):
        db = Database()
        # Pass filters
        u_id = self.filter_user_id if hasattr(self, 'filter_user_id') else "All"
        data = db.get_all_expenses_admin(user_id=u_id, category=self.filter_cat, month=self.filter_month, year=self.filter_year)
        db.close()
        
        display_data = []
        for row in data:
            # row: id, amount, category, date, note, user_id, type, username
            display_data.append({
                "expense_id": str(row[0]),
                "category": row[2],
                "amount": f"{row[1]:.2f}",
                "date": row[3],
                "note": row[4] or "",
                "user": row[7],
                "icon": "cash-minus" if row[6] == "Expense" else "cash-plus"
            })
        self.ids.rv_expenses.data = display_data

    # ... (rest of methods)

    def open_year_filter(self):
        import datetime
        current_year = datetime.date.today().year
        years = ["All"] + [str(current_year - i) for i in range(5)] # Last 5 years
        
        menu_items = [{
            "text": y,
            "on_release": lambda x=y: self.set_year(x)
        } for y in years]
        
        self.menu_year = MDDropdownMenu(
             caller=self.ids.btn_filter_year,
             items=menu_items,
             width_mult=4,
        )
        self.menu_year.open()
        
    def set_year(self, year):
        self.ids.btn_filter_year.text = f"Year: {year}"
        self.filter_year = year
        self.menu_year.dismiss()
        self.load_expenses()

    def set_month(self, month):
        self.ids.btn_filter_month.text = f"Month: {month}"
        self.filter_month = month
        self.menu_month.dismiss()
        self.load_expenses()

    def export_current_view(self):
        data = self.ids.rv_expenses.data
        if not data: return
        
        filename = f"export_admin_{self.filter_year}_{self.filter_month}.csv"
        path = os.path.join(os.getcwd(), filename)
        
        with open(path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "User", "Category", "Amount", "Note"])
            for item in data:
                writer.writerow([item['date'], item['user'], item['category'], item['amount'], item['note']])
                
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(
            MDSnackbarText(text=f"Exported to {filename}"),
        ).open()

    # --- Add/Edit Dialog ---
    def show_add_edit_dialog(self, expense_data=None):
        self.edit_expense_id = expense_data["id"] if expense_data else None
        
        # Helper to get users for dropdown
        db = Database()
        users = db.get_all_users() # id, username...
        # Also need categories. Since admin adds, maybe show ALL system cats? 
        # Or if filtering by user, show their cats? Let's just show System Cats + Generic for now to be safe/simple.
        cats = db.get_categories(scope='admin')
        db.close()
        
        # Content Layout
        self.dialog_content = MDBoxLayout(orientation="vertical", spacing="12dp", adaptive_height=True)
        
        # User Selection (Only if adding new, or maybe allowed to change?)
        self.btn_user_select = MDButton(style="outlined")
        self.btn_user_select.add_widget(MDButtonText(text=f"User: {expense_data['user']}" if expense_data else "Select User"))
        self.btn_user_select.bind(on_release=lambda x: self.open_user_select_menu(users))
        self.selected_user_id = None 
        if expense_data:
             pass 

        # Amount
        self.field_amount = MDTextField(mode="outlined", text=expense_data["amount"] if expense_data else "")
        self.field_amount.add_widget(MDTextFieldHintText(text="Amount"))
        
        # Category
        self.btn_cat_select = MDButton(style="outlined")
        self.btn_cat_select.add_widget(MDButtonText(text=f"Category: {expense_data['category']}" if expense_data else "Select Category"))
        self.btn_cat_select.bind(on_release=lambda x: self.open_cat_select_menu(cats))
        
        # Date (Default today)
        from datetime import date
        current_date = expense_data["date"] if expense_data else date.today().strftime("%Y-%m-%d")
        self.field_date = MDTextField(mode="outlined", text=current_date)
        self.field_date.add_widget(MDTextFieldHintText(text="Date (YYYY-MM-DD)"))

        # Note
        self.field_note = MDTextField(mode="outlined", text=expense_data["note"] if expense_data else "")
        self.field_note.add_widget(MDTextFieldHintText(text="Note"))
        
        # Type
        type_box = MDBoxLayout(adaptive_height=True, spacing="12dp")
        
        is_expense = (not expense_data or expense_data['icon']=='cash-minus')
        
        self.btn_expense = MDButton(
            style="filled" if is_expense else "outlined",
            theme_bg_color="Custom",
            md_bg_color=(1, 0.3, 0.3, 1) if is_expense else (0,0,0,0)
        )
        self.btn_expense.add_widget(MDButtonText(text="Expense", theme_text_color="Custom", text_color=(1,1,1,1) if is_expense else (0.5,0.5,0.5,1)))
        self.btn_expense.bind(on_release=lambda x: self.set_dialog_type("Expense"))
        
        self.btn_income = MDButton(
            style="filled" if not is_expense else "outlined",
            theme_bg_color="Custom",
            md_bg_color=(0.2, 0.7, 0.3, 1) if not is_expense else (0,0,0,0)
        )
        self.btn_income.add_widget(MDButtonText(text="Income", theme_text_color="Custom", text_color=(1,1,1,1) if not is_expense else (0.5,0.5,0.5,1)))
        self.btn_income.bind(on_release=lambda x: self.set_dialog_type("Income"))
        
        self.dialog_type = "Expense" if is_expense else "Income"
        
        type_box.add_widget(self.btn_expense)
        type_box.add_widget(self.btn_income)

        self.dialog_content.add_widget(self.btn_user_select)
        self.dialog_content.add_widget(self.field_amount)
        self.dialog_content.add_widget(self.btn_cat_select)
        self.dialog_content.add_widget(self.field_date)
        self.dialog_content.add_widget(self.field_note)
        self.dialog_content.add_widget(type_box)

        button_container = MDDialogButtonContainer(spacing="8dp")
        button_container.add_widget(MDButton(MDButtonText(text="CANCEL"), style="text", on_release=lambda x: self.dialog.dismiss()))
        
        if expense_data:
             button_container.add_widget(MDButton(MDButtonText(text="DELETE", theme_text_color="Error"), style="text", on_release=lambda x: self.delete_expense(self.edit_expense_id)))
             
        button_container.add_widget(MDButton(MDButtonText(text="SAVE"), style="text", on_release=self.save_expense))

        from kivymd.uix.dialog import MDDialogContentContainer
        
        self.dialog = MDDialog(
            MDDialogHeadlineText(text="Edit Expense" if expense_data else "Add Expense"),
            MDDialogContentContainer(
                self.dialog_content,
                orientation="vertical",
            ),
            button_container
        )
        self.dialog.open()
        
    def delete_expense(self, expense_id):
        self.dialog.dismiss()
        db = Database()
        db.delete_expense(expense_id)
        db.close()
        self.load_expenses()
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(MDSnackbarText(text="Expense Deleted")).open()
        
    def open_user_select_menu(self, users):
        menu_items = [{
            "text": u[1],
            "on_release": lambda x=u[1], y=u[0]: self.set_dialog_user(x, y)
        } for u in users]
        MDDropdownMenu(caller=self.btn_user_select, items=menu_items, width_mult=4).open()
        
    def set_dialog_user(self, name, uid):
        self.btn_user_select.children[0].text = f"User: {name}"
        self.selected_user_id = uid 
        
    def open_cat_select_menu(self, cats):
        menu_items = [{
            "text": c[1],
            "on_release": lambda x=c[1]: self.set_dialog_cat(x)
        } for c in cats]
        MDDropdownMenu(caller=self.btn_cat_select, items=menu_items, width_mult=4).open()

    def set_dialog_cat(self, name):
        self.btn_cat_select.children[0].text = f"Category: {name}"
        
    def set_dialog_type(self, t):
        self.dialog_type = t
        if t == "Expense":
             self.btn_expense.style = "filled"
             self.btn_expense.md_bg_color = (1, 0.3, 0.3, 1)
             self.btn_expense.children[0].text_color = (1,1,1,1)
             
             self.btn_income.style = "outlined"
             self.btn_income.md_bg_color = (0,0,0,0)
             self.btn_income.children[0].text_color = (0.5,0.5,0.5,1)
        else:
             self.btn_income.style = "filled"
             self.btn_income.md_bg_color = (0.2, 0.7, 0.3, 1)
             self.btn_income.children[0].text_color = (1,1,1,1)
             
             self.btn_expense.style = "outlined"
             self.btn_expense.md_bg_color = (0,0,0,0)
             self.btn_expense.children[0].text_color = (0.5,0.5,0.5,1)

    def save_expense(self, instance):
        amount = self.field_amount.text
        date = self.field_date.text
        note = self.field_note.text
        cat_text = self.btn_cat_select.children[0].text
        user_text = self.btn_user_select.children[0].text
        
        if "Select" in cat_text or "Select" in user_text or not amount:
             return 
             
        category = cat_text.replace("Category: ", "")
        
        # If editing, we might not have selected_user_id set if we didn't touch the dropdown
        # But for 'Add', we need it. 
        # For 'Edit', strict user change might be tricky without ID. 
        # Let's rely on self.selected_user_id being set. 
        # Requirement: "Add expense records". "Edit expense records".
        # If editing, we keep original user if not changed. But `edit_expense_id` is key.
        
        db = Database()
        if self.edit_expense_id:
             db.update_expense(self.edit_expense_id, float(amount), category, date, note, self.dialog_type)
        else:
             if self.selected_user_id:
                db.add_expense(float(amount), category, date, note, self.selected_user_id, self.dialog_type)
        db.close()
        self.dialog.dismiss()
        self.load_expenses()

    # --- Filters Logic ---
    def open_user_filter(self):
        db = Database()
        users = db.get_all_users()
        db.close()
        
        menu_items = [{"text": "All", "on_release": lambda: self.set_user("All", "All")}]
        for u in users:
            menu_items.append({
                "text": u[1],
                "on_release": lambda x=u[1], y=u[0]: self.set_user(x, y)
            })
            
        self.menu_user = MDDropdownMenu(
            caller=self.ids.btn_filter_user,
            items=menu_items,
            width_mult=4,
        )
        self.menu_user.open()
        
    def set_user(self, name, uid):
        self.ids.btn_filter_user.text = f"User: {name}"
        self.filter_user = name
        self.filter_user_id = uid if name != "All" else "All"
        self.menu_user.dismiss()
        self.load_expenses()

    def open_cat_filter(self):
        # Static cats + DB cats logic? For now hardcoded common + DB load
        db = Database()
        cats_db = db.get_categories()
        db.close()
        cats = ["All"] + [c[1] for c in cats_db]
        
        menu_items = [{
            "text": c,
            "on_release": lambda x=c: self.set_cat(x)
        } for c in cats]
        
        self.menu_cat = MDDropdownMenu(
             caller=self.ids.btn_filter_cat,
             items=menu_items,
             width_mult=4,
        )
        self.menu_cat.open()

    def set_cat(self, cat):
        self.ids.btn_filter_cat.text = f"Cat: {cat}"
        self.filter_cat = cat
        self.menu_cat.dismiss()
        self.load_expenses()

    def open_month_filter(self):
        # Just last 12 months dynamically
        import datetime
        from dateutil.relativedelta import relativedelta
        
        today = datetime.date.today()
        months = ["All"]
        for i in range(12):
            d = today - relativedelta(months=i)
            months.append(d.strftime("%Y-%m"))
            
        menu_items = [{
            "text": m,
            "on_release": lambda x=m: self.set_month(x)
        } for m in months]
        
        self.menu_month = MDDropdownMenu(
             caller=self.ids.btn_filter_month,
             items=menu_items,
             width_mult=4,
        )
        self.menu_month.open()

    def set_month(self, month):
        self.ids.btn_filter_month.text = f"Month: {month}"
        self.filter_month = month
        self.menu_month.dismiss()
        self.load_expenses()

    def export_current_view(self):
        data = self.ids.rv_expenses.data
        if not data: return
        
        filename = f"export_admin_{self.filter_year}_{self.filter_month}.csv"
        path = os.path.join(os.getcwd(), filename) # Save to CWD
        
        with open(path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "User", "Category", "Amount", "Note"])
            for item in data:
                writer.writerow([item['date'], item['user'], item['category'], item['amount'], item['note']])
                
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(
            MDSnackbarText(text=f"Exported to {filename}"),
        ).open()
