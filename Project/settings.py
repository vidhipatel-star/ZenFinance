from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.dialog import (
    MDDialog,
    MDDialogHeadlineText,
    MDDialogSupportingText,
    MDDialogButtonContainer,
    MDDialogContentContainer,
)
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout


class SettingsScreen(MDScreen):

    def toggle_theme(self, switch, value):
        app = MDApp.get_running_app()
        app.toggle_theme(value)

    def show_budget_dialog(self):
        # 1. Input Field
        self.budget_field = MDTextField(
            mode="outlined",
        )
        from kivymd.uix.textfield import MDTextFieldHintText
        self.budget_field.add_widget(MDTextFieldHintText(text="Budget Amount"))

        # 2. Content Layout
        content = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="12dp",
            padding=("0dp", "12dp", "0dp", "0dp") # Add some top padding inside content
        )
        content.add_widget(self.budget_field)

        # 3. Dialog Construction
        self.dialog_budget = MDDialog(
            # Headline
            MDDialogHeadlineText(
                text="Monthly Budget",
                halign="left",
            ),
            # Supporting Text
            MDDialogSupportingText(
                text="Set your monthly budget to track your spending",
                halign="left",
            ),
            # Content (Input)
            MDDialogContentContainer(
                content,
            ),
            # Buttons
            MDDialogButtonContainer(
                MDButton(
                    MDButtonText(text="Cancel"),
                    style="text",
                    on_release=lambda x: self.dialog_budget.dismiss()
                ),
                MDButton(
                    MDButtonText(text="Save", theme_text_color="Custom", text_color=[1,1,1,1]),
                    style="filled", # Filled button for emphasis
                    theme_bg_color="Custom",
                    md_bg_color=[0.4, 0.4, 1.0, 1], # Approximate blue/purple from image
                    on_release=self.save_budget_from_dialog
                ),
                spacing="8dp",
            ),
        )
        self.dialog_budget.open()

    def save_budget_from_dialog(self, instance):
        amount = self.budget_field.text
        self.save_budget(amount)
        self.dialog_budget.dismiss()

    def save_budget(self, amount):
        if not amount: return
        try:
            val = float(amount)
        except ValueError:
            return
            
        app = MDApp.get_running_app()
        if app.user_id:
            from database import Database
            import datetime
            db = Database()
            # Save for current month
            period = datetime.date.today().strftime("%Y-%m")
            db.set_budget(period, val, app.user_id)
            db.close()
            print(f"Budget for {period} saved: {val}")
            
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            MDSnackbar(MDSnackbarText(text=f"Budget set to ${val}")).open()

    def toggle_budget_warning(self, switch, value):
        app = MDApp.get_running_app()
        app.budget_warning_enabled = value

    def show_high_spend_alert(self):
        app = MDApp.get_running_app()
        if not app.user_id: return
        
        from database import Database
        db = Database()
        high_expenses = db.get_high_expenses(limit=5, threshold=1000) 
        db.close()
        
        if high_expenses:
            items = [f"{x[2]}: ${x[1]} ({x[3]})" for x in high_expenses]
            
            self.dialog_alert = MDDialog(
                MDDialogHeadlineText(
                    text="High Spending Alert",
                ),
                MDDialogSupportingText(
                    text="The following expenses are unusually high:\n\n" + "\n".join(items),
                ),
                MDDialogButtonContainer(
                    MDButton(
                        MDButtonText(text="OK"),
                        style="text",
                        on_release=lambda x: self.dialog_alert.dismiss()
                    ),
                    spacing="8dp",
                ),
            )
            self.dialog_alert.open()
        else:
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            MDSnackbar(MDSnackbarText(text="No high spending detected based on threshold.")).open()

    def open_category_manager(self):
        app = MDApp.get_running_app()
        app.switch_screen("manage_categories")

    def open_income_manager(self):
        app = MDApp.get_running_app()
        app.switch_screen("manage_categories")

    def export_data(self):
        app = MDApp.get_running_app()
        if not app.user_id: return
        
        from database import Database
        import csv
        import os
        
        db = Database()
        data = db.export_user_data(app.user_id)
        db.close()
        
        filename = f"export_{app.username}_{app.current_date}.csv"
        filepath = os.path.abspath(filename)
        
        with open(filepath, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["--- TRANSACTIONS ---"])
            writer.writerow(["Date", "Category", "Amount", "Type", "Note"])
            writer.writerows(data.get('transactions', []))
            
            writer.writerow([])
            writer.writerow(["--- CUSTOM CATEGORIES ---"])
            writer.writerow(["Name", "Type"])
            writer.writerows(data.get('categories', []))

        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(MDSnackbarText(text=f"Data exported to {filename}")).open()

    def confirm_clear_data(self):
        self.dialog = MDDialog(
            MDDialogHeadlineText(
                text="Confirm Delete",
            ),
            MDDialogSupportingText(
                text="Are you sure you want to PERMANENTLY delete all your data? This cannot be undone.",
            ),
            MDDialogButtonContainer(
                MDButton(
                    MDButtonText(text="CANCEL"),
                    style="text",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDButton(
                    MDButtonText(text="DELETE ALL"),
                    style="text",
                    theme_text_color="Error",
                    on_release=self.clear_data
                ),
                spacing="8dp",
            ),
        )
        self.dialog.open()

    def clear_data(self, *args):
        self.dialog.dismiss()
        app = MDApp.get_running_app()
        if app.user_id:
            from database import Database
            db = Database()
            db.delete_user_complete(app.user_id)
            db.close()
            app.logout() 
            
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            MDSnackbar(MDSnackbarText(text="All data deleted. Account removed.")).open()


class ProfileScreen(MDScreen):
    pass
