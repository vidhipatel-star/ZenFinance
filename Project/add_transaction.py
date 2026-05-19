from kivymd.uix.screen import MDScreen
from kivy.properties import StringProperty
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.pickers import MDModalDatePicker
from kivymd.app import MDApp
from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
from kivy.metrics import dp
from database import Database


class AddTransactionScreen(MDScreen):

    tran_type = StringProperty("")
    selected_category = StringProperty("")
    selected_date = StringProperty("")

    def on_pre_enter(self):
        self.reset_form()

    def reset_form(self):
        self.tran_type = ""
        self.selected_category = ""
        self.selected_date = ""
        self.ids.amount_field.text = ""
        self.ids.title_field.text = ""
        self.ids.category_field.text = ""
        self.ids.date_field.text = ""

    def select_type(self, value):
        self.tran_type = value

    # ---------- DATE ----------
    def open_date_picker(self):
        picker = MDModalDatePicker()
        picker.bind(on_ok=self.set_date)
        picker.open()

    def set_date(self, picker):
        date_obj = picker.get_date()[0]
        self.selected_date = date_obj.strftime("%Y-%m-%d")
        self.ids.date_field.text = self.selected_date
        picker.dismiss()

    # ---------- CATEGORY ----------
    def open_category_menu(self):
        app = MDApp.get_running_app()
        from database import Database
        db = Database()
        cats = db.get_categories(app.user_id)
        db.close()

        # Filter based on transaction type if selected, otherwise show all relevant
        filter_type = self.tran_type if self.tran_type in ["Expense", "Income"] else None
        
        items = []
        for c in cats:
            # c: (id, name, icon, type, color)
            if filter_type and c[3] != filter_type and c[3] != "Both":
                continue
            
            items.append({
                "text": c[1],
                "on_release": lambda x=c[1]: self.set_category(x)
            })

        self.menu = MDDropdownMenu(
            caller=self.ids.category_field,
            items=items,
            width=dp(180),
            max_height=dp(240),
        )
        self.menu.open()



    def set_category(self, value):
        self.selected_category = value
        self.ids.category_field.text = value
        self.menu.dismiss()

    # ---------- SAVE ----------
    def save_transaction(self):
        amount = self.ids.amount_field.text
        title = self.ids.title_field.text

        if not amount or not title or not self.tran_type:
            MDSnackbar(
                MDSnackbarText(text="Please fill all required fields")
            ).open()
            return

        app = MDApp.get_running_app()
        db = Database()

        db.add_expense(
            amount=float(amount),
            category=self.selected_category or "Others",
            date=self.selected_date or app.current_date,
            note=title,
            user_id=app.user_id,
            tran_type=self.tran_type
        )

        db.close()

        MDSnackbar(
            MDSnackbarText(text="Transaction Saved Successfully")
        ).open()

        app.switch_screen("home_screen")
