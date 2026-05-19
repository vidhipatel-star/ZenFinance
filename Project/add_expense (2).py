from kivy.properties import ListProperty, StringProperty
from kivy.uix.screenmanager import Screen
from datetime import datetime
from kivy.app import App


class AddExpenseScreen(Screen):
    today_date = StringProperty(datetime.now().strftime("%d %b %Y"))
    amount = StringProperty("")
    note = StringProperty("")
    category = StringProperty("")
    categories = ListProperty([])

    def on_enter(self):
        self.load_categories()

    def load_categories(self):
        app = App.get_running_app()
        from database import Database
        db = Database()
        cats = db.get_categories(app.user_id)
        db.close()
        
        # Filter for Expense type
        self.categories = [c[1] for c in cats if c[3] == 'Expense']
        if not self.categories:
            self.categories = ["Others"]

    def select_category(self, category_name):
        self.category = category_name

    def save_transaction(self):
        if not self.amount or float(self.amount) <= 0:
            print("Please enter a valid amount")
            return

        # Save to Database
        from database import Database
        app = App.get_running_app()
        db = Database()
        # Ensure date format matches YYYY-MM-DD for consistency
        try:
            date_obj = datetime.strptime(self.today_date, "%d %b %Y")
            formatted_date = date_obj.strftime("%Y-%m-%d")
        except:
            formatted_date = datetime.now().strftime("%Y-%m-%d")

        db.add_expense(
            float(self.amount), 
            self.category if self.category else "Others", 
            formatted_date, 
            self.note, 
            app.user_id,
            "Expense"
        )
        db.close()

        # Refresh Transactions Screen
        main_screen = app.root.get_screen("main_screen")
        tran_screen = main_screen.ids.nav_screen_manager.get_screen("transactions_screen")
        tran_screen.load_transactions()
        
        # Confirmation snackbar
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(MDSnackbarText(text="Expense saved!")).open()

        print(f"Expense Saved: {self.amount}, {self.category}, {self.note}, {self.today_date}")

        # Reset fields
        self.amount = ""
        self.note = ""
        self.category = ""

    def save_and_add_another(self):
        self.save_transaction()
