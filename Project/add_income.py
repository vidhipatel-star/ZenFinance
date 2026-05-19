from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty
from datetime import datetime
from kivy.app import App

class AddIncomeScreen(Screen):
    today_date = StringProperty(datetime.now().strftime("%d %b %Y"))
    amount = StringProperty("")
    note = StringProperty("")
    source = StringProperty("Select Source")
    selected_source = StringProperty("")
    transaction_type = StringProperty("Income")

    sources = ["Freelance", "Primary Job", "Rental Income", "Side Hustle"]

    def on_enter(self):
        self.load_sources()

    def load_sources(self):
        self.ids.sources_grid.clear_widgets()
        app = App.get_running_app()
        from database import Database
        db = Database()
        categories = db.get_categories(app.user_id)
        db.close()
        
        # Factory for IncomeSourceItem
        from kivy.factory import Factory
        # Define IncomeSourceItem dynamic class access if it's not available in python directly
        # Since it's defined in KV as <IncomeSourceItem@...>, we can access via Factory
        
        for cat in categories:
            if cat[3] == "Income":
                item = Factory.IncomeSourceItem()
                item.icon = cat[2] if len(cat[2]) < 5 else "💰" # Use emoji if it's not a material icon name, or fallback. 
                # Note: The original hardcoded items used emojis. The DB likely has material icon names (e.g. "cash"). 
                # If IncomeSourceItem expects text/emoji icons, we might need a mapping or check.
                # Assuming simple text icons or adapting.
                # In manage_categories, we store whatever icon string.
                # If we want to support both, we might need to check.
                # Let's just use the name for now or a generic one if it's an icon name.
                
                item.text = cat[1]
                # Bind binding for selection manually since kv binding won't work easily dynamically
                # We can't use 'root.selected_source == ...' logic directly in python object easily without property binding
                # Easier: Set 'selected' based on current value updates?
                # Actually, simpler: when pressed call select_source. 
                # The 'selected' property update needs to be bound.
                
                # Check how to bind 'selected' property:
                # We can bind the screen's selected_source property to update the items?
                # Or just re-render? Re-rendering is heavy.
                # Let's add a method to update visual selection states.
                item.bind(on_release=lambda x, name=cat[1]: self.select_source(name))
                self.ids.sources_grid.add_widget(item)
        
        self.update_selection_visuals()

    def on_selected_source(self, instance, value):
        self.update_selection_visuals()

    def update_selection_visuals(self):
        for child in self.ids.sources_grid.children:
             child.selected = (child.text == self.selected_source)

    def select_source(self, source_name):
        self.selected_source = source_name
        self.source = source_name

    def save_transaction(self):
        if not self.amount or float(self.amount) <= 0:
            print("Enter a valid amount")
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
            self.source if self.source != "Select Source" else "Income", 
            formatted_date, 
            self.note, 
            app.user_id,
            "Income"
        )
        db.close()

        # Refresh Transactions Screen
        main_screen = app.root.get_screen("main_screen")
        tran_screen = main_screen.ids.nav_screen_manager.get_screen("transactions_screen")
        tran_screen.load_transactions()
        
        # Confirmation snackbar
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(MDSnackbarText(text="Income saved!")).open()

        print(f"Income Saved: {self.amount}, {self.source}, {self.note}, {self.today_date}")

        # Reset input fields
        self.amount = ""
        self.note = ""
        self.selected_source = ""
        self.source = "Select Source"

    def save_and_add_another(self):
        self.save_transaction()
