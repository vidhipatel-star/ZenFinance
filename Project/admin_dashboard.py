from kivymd.uix.screen import MDScreen
from kivymd.uix.list import MDListItem
from kivy.properties import StringProperty, ColorProperty, ObjectProperty
from kivy.clock import Clock
from database import Database
from kivymd.app import MDApp
from admin_charts import AdminBarChart
# Re-using ZenPieChart from main if possible, but let's implement a wrapper or simple version logic 
# locally or ensure main.py's implementation is accessible. 
# Since main.py runs the app, we can access ZenPieChart via Builder if defined? 
# No, it's a python class. Let's just import it or redefine a similar one in admin_charts.py?
# For simplicity, let's assume we can use the canvas logic in a new widget or just import from main if circular ref not an issue.
# Warning: importing main from here might cause circular import. 
# Better to put Charts in a separate file or redefine. I created admin_charts.py for bar, let's add pie there too later.
# For now, let's focus on logic.
from kivy.uix.behaviors import ButtonBehavior
from kivymd.uix.list import MDListItemLeadingIcon, MDListItemTrailingIcon

class ClickableTrailingIcon(ButtonBehavior, MDListItemTrailingIcon):
    pass

class AdminMainScreen(MDScreen):
    def switch_tab(self, tab_name):
        self.ids.admin_screen_manager.current = tab_name

class AdminOverviewScreen(MDScreen):
    pie_data = ObjectProperty({})
    bar_data = ObjectProperty([])
    
    def on_enter(self):
        Clock.schedule_once(lambda dt: self.load_stats(), 0)
        
    def load_stats(self):
        db = Database()
        stats = db.get_dashboard_stats_advanced()
        monthly_data = db.get_monthly_chart_data()
        category_data = db.get_category_pie_data()
        high_expenses = db.get_high_expenses(threshold=500) # Alert threshold
        # Update Counters
        self.ids.card_users.value = str(stats["total_users"])
        self.ids.card_users.sub_text = f"{stats['active_users']} Active"
        
        self.ids.card_income.value = f"${stats['total_income']:.2f}"
        self.ids.card_income.sub_text = "To Date"
        
        self.ids.card_expenses.value = f"${stats['total_expenses']:.2f}"
        self.ids.card_expenses.sub_text = "To Date"
        
        self.ids.card_txns.value = str(stats["total_transactions"])
        self.ids.card_txns.sub_text = "Total"
        
        # Update Charts
        # Bar Data: [(Month, Val), ...] reverse to show Jan -> Jun
        self.bar_data = sorted(monthly_data, key=lambda x: x[0]) 
        self.ids.bar_chart.data = self.bar_data
        self.ids.bar_chart.update_chart()
        
        # We also need to fetch Income trend for comparison or switching
        self.income_bar_data = sorted(db.get_monthly_chart_data(tran_type="Income"), key=lambda x: x[0])
        
        # Pie Data: {Cat: Val}
        p_data = {row[0]: row[1] for row in category_data}
        self.pie_data = p_data
        self.ids.pie_chart.data = p_data
        self.ids.pie_chart.update_chart()
        
        db.close()
        
        # Update Alerts
        self.update_alerts(high_expenses)
        
    def update_alerts(self, expenses):
        container = self.ids.alerts_list
        container.clear_widgets()
        
        if not expenses:
            return

        from kivymd.uix.list import MDListItem, MDListItemHeadlineText, MDListItemSupportingText, MDListItemLeadingIcon
        
        for exp in expenses:
            # exp: id, amount, category, date, username
            item = MDListItem(
                MDListItemLeadingIcon(icon="alert-circle", theme_text_color="Custom", text_color=(1, 0, 0, 1)),
                MDListItemHeadlineText(text=f"High Spend: ${exp[1]} ({exp[2]})"),
                MDListItemSupportingText(text=f"User: {exp[4]} | On: {exp[3]}"),
            )
            container.add_widget(item)

from kivymd.uix.dialog import MDDialog, MDDialogIcon, MDDialogHeadlineText, MDDialogSupportingText, MDDialogButtonContainer
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.boxlayout import MDBoxLayout

class UserDetailsContent(MDBoxLayout):
    total_expense = StringProperty("$0.00")
    total_income = StringProperty("$0.00")
    txn_count = StringProperty("0")

class UserListItem(MDListItem):
    username = StringProperty()
    email = StringProperty()
    user_id = StringProperty()
    is_active = StringProperty() # "1" or "0"
    status_icon = StringProperty("lock-open-variant")
    status_color = ColorProperty((0.2, 0.7, 0.3, 1))
    
    def toggle_status(self):
        app = MDApp.get_running_app()
        new_status = app.toggle_user_status(int(self.user_id), int(self.is_active))
        self.is_active = str(new_status)
        self.update_icon()
        
    def update_icon(self):
        if str(self.is_active) == "1":
            self.status_icon = "check-circle"
            self.status_color = (0.2, 0.7, 0.3, 1) # Green
        else:
            self.status_icon = "cancel"
            self.status_color = (0.8, 0.2, 0.2, 1) # Red

    def show_details(self):
        # Fetch details
        db = Database()
        details = db.get_user_details(self.user_id)
        db.close()
        
        if not details: return
        
        content = UserDetailsContent()
        content.total_expense = f"${details['total_expense']:.2f}"
        content.total_income = f"${details['total_income']:.2f}"
        content.txn_count = str(details['txn_count'])
        
        self.dialog = MDDialog(
            MDDialogHeadlineText(text=self.username),
            content,
            MDDialogButtonContainer(
                MDButton(
                    MDButtonText(text="DELETE USER", theme_text_color="Error"),
                    style="text",
                    on_release=lambda x: self.delete_user_confirm()
                ),
                MDButton(
                    MDButtonText(text="Close"),
                    style="text",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                spacing="8dp",
            )
        )
        self.dialog.open()

    def delete_user_confirm(self):
        self.dialog.dismiss()
        # Confirmation Dialog
        self.confirm_dialog = MDDialog(
            MDDialogHeadlineText(text="Delete User?"),
            MDDialogSupportingText(text="This will delete all user data permanently."),
            MDDialogButtonContainer(
                MDButton(
                    MDButtonText(text="CANCEL"),
                    style="text",
                    on_release=lambda x: self.confirm_dialog.dismiss()
                ),
                MDButton(
                    MDButtonText(text="DELETE", theme_text_color="Error"),
                    style="text",
                    on_release=lambda x: self.do_delete()
                ),
                spacing="8dp",
            )
        )
        self.confirm_dialog.open()
        
    def do_delete(self):
        self.confirm_dialog.dismiss()
        db = Database()
        db.delete_user_complete(self.user_id)
        db.close()
        
        # Refresh list
        app = MDApp.get_running_app()
        screen = app.root.get_screen("admin_dashboard").ids.admin_screen_manager.get_screen("admin_users")
        screen.load_users()

class AdminUsersScreen(MDScreen):
    def load_users(self):
        db = Database()
        users = db.get_all_users()
        db.close()
        
        data = []
        for u in users:
            # u: (id, username, email, is_active)
            is_active = str(u[3])
            
            # Initial icon determination
            icon_name = "check-circle" if is_active == "1" else "cancel"
            color = (0.2, 0.7, 0.3, 1) if is_active == "1" else (0.8, 0.2, 0.2, 1)
            
            data.append({
                "username": u[1],
                "email": u[2],
                "user_id": str(u[0]),
                "is_active": is_active,
                "status_icon": icon_name,
                "status_color": color
            })
        
        self.ids.rv_users.data = data

class AdminSettingsScreen(MDScreen):
    def change_password(self):
        new_pw = self.ids.new_password.text
        confirm_pw = self.ids.confirm_password.text
        
        if not new_pw or not confirm_pw:
            self.show_message("Please fill all fields")
            return
            
        if new_pw != confirm_pw:
            self.show_message("Passwords do not match")
            return
            
        db = Database()
        success = db.change_admin_password(new_pw)
        db.close()
        
        if success:
            self.show_message("Password updated successfully")
            self.ids.new_password.text = ""
            self.ids.confirm_password.text = ""
        else:
            self.show_message("Failed to update password")

    def show_message(self, text):
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(MDSnackbarText(text=text)).open()
