from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager
from kivy.animation import Animation
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.snackbar import MDSnackbar
from kivymd.uix.button import MDButton

# Updated imports for new KivyMD 2.0
try:
    from kivymd.uix.list import MDListItem, MDListItemLeadingIcon, MDListItemHeadlineText, MDListItemSupportingText
except ImportError:
    from kivymd.uix.list.list import MDListItem

try:
    from kivymd.uix.pickers import MDModalDatePicker as MDDatePicker
except ImportError:
    try:
        from kivymd.uix.pickers.datepicker import MDModalDatePicker as MDDatePicker
    except ImportError:
        from kivymd.uix.picker import MDDatePicker # type: ignore

from kivy.lang import Builder
from kivy.core.window import Window
from kivy.properties import StringProperty, ObjectProperty, NumericProperty, ListProperty
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Rectangle
from kivy.metrics import dp
import datetime
from kivymd.uix.segmentedbutton import (
    MDSegmentedButton, 
    MDSegmentedButtonItem, 
    MDSegmentButtonLabel, 
    MDSegmentButtonIcon
)

from database import Database
from add_expense import AddExpenseScreen
from add_income import AddIncomeScreen
from transaction import TransactionsScreen, ExpenseItem
from home import HomeScreen
from analysis import AnalysisScreen
from settings import SettingsScreen, ProfileScreen
from add_transaction import AddTransactionScreen
from admin_login import AdminLoginScreen
from admin_dashboard import AdminMainScreen, AdminOverviewScreen, AdminUsersScreen, AdminSettingsScreen, UserListItem, UserDetailsContent, ClickableTrailingIcon
from admin_expenses import AdminExpensesScreen, AdminExpenseItem
from admin_categories import AdminCategoriesScreen, AdminCategoryItem
from admin_reports import AdminReportsScreen
from manage_categories import ManageCategoriesScreen

Window.size = (360, 640)

# ----------------- CUSTOM CHARTS -----------------
from kivy.uix.widget import Widget

class ZenPieChart(Widget):
    data = ObjectProperty({})

    def update_chart(self):
        self.canvas.clear()
        if not self.data:
            return
        
        total = sum(self.data.values())
        if total == 0: return

        angle_start = 0
        center_x = self.center_x
        center_y = self.center_y
        radius = min(self.width, self.height) / 2.5

        colors = [
            (0.85, 0.95, 0.9, 1), # Pastel Mint
            (1.0, 0.95, 0.7, 1), # Muted Yellow
            (0.8, 0.8, 0.8, 1), # Light Gray
            (0.6, 0.8, 0.75, 1), # Soft Teal
            (1.0, 0.9, 0.8, 1), # Soft Peach/Cream
            (0.9, 0.9, 0.95, 1)  # Soft Blue/Gray
        ]

        with self.canvas:
            for i, (cat, val) in enumerate(self.data.items()):
                angle_end = angle_start + (360 * (val / total))
                Color(*colors[i % len(colors)])
                Ellipse(
                    pos=(center_x - radius, center_y - radius),
                    size=(radius*2, radius*2),
                    angle_start=angle_start,
                    angle_end=angle_end
                )
                angle_start = angle_end


# ----------------- SCREENS -----------------
import json
import os

# ----------------- SCREENS -----------------
class SplashScreen(MDScreen):

    def on_enter(self):
        Clock.schedule_once(self.start_animation, 0)

    def start_animation(self, dt):
        logo = self.ids.logo_container

        logo.size = (dp(80), dp(80))
        logo.opacity = 0

        anim = (
            Animation(
                size=(dp(220), dp(220)),
                opacity=1,
                duration=1.5,
                t="out_back"
            ) +
            Animation(
                size=(dp(150), dp(150)),
                duration=1.0
            )
        )

        anim.start(logo)

        Clock.schedule_once(self.switch_to_next, 3.5)

    def switch_to_next(self, dt):
        app = MDApp.get_running_app()
        if app.load_session():
            self.manager.current = "main_screen"
        else:
            self.manager.current = "login"

class LoginScreen(MDScreen):
    def do_login(self, email, password):
        if not email or not password:
            self.ids.error_label.text = "Please enter email and password"
            return

        db = Database()
        success, user_data = db.authenticate_user(email, password)
        db.close()

        if success:
            app = MDApp.get_running_app()
            app.user_id = user_data[0]
            app.username = user_data[1]
            app.save_session(app.user_id, app.username)
            
            # Load User Theme
            theme_mode = db.get_user_theme(app.user_id)
            app.update_theme_colors(theme_mode)
            
            self.manager.current = "main_screen"
            self.ids.error_label.text = ""
        else:
            self.ids.error_label.text = "Invalid credentials"

class SignupScreen(MDScreen):
    def do_signup(self, username, email, password, confirm_password):
        if not username or not email or not password:
            self.ids.error_label.text = "All fields are required"
            return
        if password != confirm_password:
            self.ids.error_label.text = "Passwords do not match"
            return

        db = Database()
        success, msg = db.register_user(username, email, password)
        db.close()

        if success:
            # Snackbar for registration success
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            MDSnackbar(
                MDSnackbarText(
                    text="Signup Successful! Please Login.",
                ),
                y=dp(24),
                pos_hint={"center_x": 0.5},
                size_hint_x=0.8,
            ).open()
            self.manager.current = "login"
        else:
            self.ids.error_label.text = msg

class ForgotPasswordScreen(MDScreen):
    def reset_password(self, email, new_password):
        if not email or not new_password:
            self.ids.msg_label.text = "Fields cannot be empty"
            self.ids.msg_label.theme_text_color = "Custom"
            self.ids.msg_label.text_color = (1, 0, 0, 1)
            return

        db = Database()
        if db.update_password(email, new_password):
            self.ids.msg_label.text = "Password Reset Successful"
            self.ids.msg_label.theme_text_color = "Custom"
            self.ids.msg_label.text_color = (0, 1, 0, 1)
            Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'login'), 1.5)
        else:
            self.ids.msg_label.text = "Email not found"
            self.ids.msg_label.theme_text_color = "Custom"
            self.ids.msg_label.text_color = (1, 0, 0, 1)
        db.close()

class MainScreen(MDScreen):
    """Container for Bottom Navigation"""
    pass



# ----------------- APP -----------------
class ZenFinanceApp(MDApp):
    user_id = None
    username = StringProperty("User")
    current_date = StringProperty(datetime.date.today().strftime('%Y-%m-%d'))
    selected_category = StringProperty("Food")
    # Legacy dict for initial fallback, but we should fetch from DB now
    category_icons = {
        "Food": "food",
        "Travel": "bus",
        "Shopping": "cart",
        "Health": "heart",
        "Salary": "cash",
        "Bills": "file-document",
        "Others": "dots-horizontal"
    }
    
    # --- Colors ---
    # ADMIN / FIXED (Always Light)
    admin_bg = ListProperty([1, 1, 1, 1])
    admin_card = ListProperty([0.95, 0.95, 0.95, 1])
    
    # DYNAMIC (Changes with Theme) - Initialized to Light Mode defaults
    mint_bg = ListProperty([1, 1, 1, 1])
    cream_card = ListProperty([0.95, 0.95, 0.95, 1])
    
    # Texts
    text_primary = ListProperty([0.1, 0.1, 0.1, 1])    # Dark Charcoal / White
    text_secondary = ListProperty([0.4, 0.4, 0.4, 1])  # Soft Gray / Light Gray
    
    # Accents
    accent_yellow = ListProperty([1, 0.8, 0, 1])
    accent_teal = ListProperty([0, 0.5, 0.5, 1])
    
    # Legacy - verifying usage before removal (mapped to primary text for now)
    dark_charcoal = ListProperty([0.1, 0.1, 0.1, 1]) 
    soft_gray = ListProperty([0.4, 0.4, 0.4, 1])
    
    session_file = "session.json"
    budget_warning_enabled = True # Default
    quick_add_type = StringProperty("Expense")
    selected_category = StringProperty("Select Category")

    def on_quick_add_type(self, instance, value):
        """Reset category when switching between Expense and Income"""
        self.selected_category = "Select Category"
        # Update Home Screen button if it exists
        try:
            home = self.root.get_screen("main_screen").ids.nav_screen_manager.get_screen("home_screen")
            if 'btn_category' in home.ids:
                home.ids.btn_category.text = "Select Category"
        except:
            pass

    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Teal"
        # MD3 doesn't use accent_palette in the same way, but keeping it for compatibility if needed

        # Load KV files
        Builder.load_file("splash.kv")
        Builder.load_file("login.kv")
        Builder.load_file("signup.kv")
        Builder.load_file("forgot_password.kv")
        Builder.load_file("home.kv")
        Builder.load_file("transaction.kv")
        Builder.load_file("analysis.kv")
        Builder.load_file("settings.kv")
        Builder.load_file("add_transaction.kv")
        Builder.load_file("manage_categories.kv")
        Builder.load_file("admin_login.kv")
        Builder.load_file("admin_dashboard.kv")
        Builder.load_file("admin_expenses.kv")
        Builder.load_file("admin_categories.kv")
        Builder.load_file("admin_reports.kv")
        
        # Main container for navigation
        Builder.load_string("""
<MainScreen>:
    MDBoxLayout:
        orientation: "vertical"
        MDScreenManager:
            id: nav_screen_manager
            HomeScreen:
                name: "home_screen"
            TransactionsScreen:
                name: "transactions_screen"
            AnalysisScreen:
                name: "analysis_screen"
            SettingsScreen:
                name: "settings_screen"

        MDNavigationBar:
            id: nav_bar
            on_switch_tabs: app.on_tab_switch(*args)
            
            MDNavigationItem:
                id: nav_home
                active: True
                MDNavigationItemIcon:
                    icon: "home"
                MDNavigationItemLabel:
                    text: "Home"
            
            MDNavigationItem:
                id: nav_transactions
                MDNavigationItemIcon:
                    icon: "format-list-bulleted"
                MDNavigationItemLabel:
                    text: "Transactions"
            
            MDNavigationItem:
                id: nav_analysis
                MDNavigationItemIcon:
                    icon: "chart-pie"
                MDNavigationItemLabel:
                    text: "Analysis"
            
            MDNavigationItem:
                id: nav_settings
                MDNavigationItemIcon:
                    icon: "cog"
                MDNavigationItemLabel:
                    text: "Settings"

<ProfileScreen>:
    MDBoxLayout:
        orientation: "vertical"
        padding: dp(24)
        spacing: dp(20)
        
        MDCircularLayout:
            size_hint: None, None
            size: dp(100), dp(100)
            pos_hint: {"center_x": .5}
            MDIcon:
                icon: "account-circle"
                font_size: "80sp"
                theme_text_color: "Custom"
                text_color: app.theme_cls.primaryColor
        
        MDLabel:
            text: app.username
            halign: "center"
            font_style: "Headline"
            role: "small"
            bold: True
            
        MDButton:
            style: "filled"
            on_release: app.logout()
            pos_hint: {"center_x": .5}
            MDButtonText:
                text: "Logout"
        
        Widget: # Spacer
""")

        sm = MDScreenManager()
        # Per user request: Login page opens first
        sm.add_widget(SplashScreen(name="splash"))
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(SignupScreen(name="signup"))
        sm.add_widget(ForgotPasswordScreen(name="forgot_password"))
        sm.add_widget(AddTransactionScreen(name="add_transaction"))
        sm.add_widget(ManageCategoriesScreen(name="manage_categories"))
        sm.add_widget(MainScreen(name="main_screen"))
        
        # Admin Screens
        sm.add_widget(AdminLoginScreen(name="admin_login"))
        sm.add_widget(AdminMainScreen(name="admin_dashboard"))

        return sm

    def on_tab_switch(self, instance_navigation_bar, instance_navigation_item, *args):
        mapping = {
            "nav_home": "home_screen",
            "nav_transactions": "transactions_screen",
            "nav_analysis": "analysis_screen",
            "nav_settings": "settings_screen"
        }
        
        # Determine screen name from widget ID
        main_screen = self.root.get_screen("main_screen")
        screen_name = "home_screen"
        for id_name, widget in main_screen.ids.items():
            if widget == instance_navigation_item:
                screen_name = mapping.get(id_name, "home_screen")
                break
        
        main_screen.ids.nav_screen_manager.current = screen_name

    def switch_screen(self, screen_name):
        main_screen = self.root.get_screen("main_screen")
        
        if screen_name in ["manage_categories", "add_transaction", "login", "signup", "splash", "admin_login", "admin_dashboard"]:
             self.root.current = screen_name
             return

        # Update ScreenManager
        self.root.current = "main_screen"
        main_screen.ids.nav_screen_manager.current = screen_name
        
        # Map screen name to nav ID
        mapping = {
            "home_screen": "nav_home",
            "transactions_screen": "nav_transactions",
            "analysis_screen": "nav_analysis",
            "settings_screen": "nav_settings"
        }
        target_id = mapping.get(screen_name)
        
        # Update Navigation Bar active state
        if target_id and target_id in main_screen.ids:
            main_screen.ids[target_id].active = True

    def save_session(self, user_id, username):
        with open(self.session_file, "w") as f:
            json.dump({"user_id": user_id, "username": username}, f)

    def load_session(self):
        if os.path.exists(self.session_file):
            try:
                with open(self.session_file, "r") as f:
                    data = json.load(f)
                    self.user_id = data["user_id"]
                    self.username = data["username"]
                    return True
            except:
                return False
        return False

    def logout(self):
        if os.path.exists(self.session_file):
            os.remove(self.session_file)
        self.user_id = None
        self.root.current = "login"

    def add_transaction_quick(self):
        """Helper for Home screen Quick Add section"""
        home = self.root.get_screen("main_screen").ids.nav_screen_manager.get_screen("home_screen")
        amount = home.ids.field_amount.text
        note = home.ids.field_note.text
        
        if not amount:
            return
            
        success = self.add_transaction(
            amount=float(amount),
            category=self.selected_category,
            date=self.current_date,
            note=note,
            tran_type=self.quick_add_type
        )
        
        if success:
            home.ids.field_amount.text = ""
            home.ids.field_note.text = ""
            home.update_dashboard()
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            MDSnackbar(MDSnackbarText(text=f"{self.quick_add_type} added!")).open()

    def add_transaction(self, amount, category, date, note, tran_type="Expense"):
        """Unified method to add transactions (Income or Expense)"""
        db = Database()
        db.add_expense(amount, category, date, note, self.user_id, tran_type)
        
        # Check Budget Warning (Expenses only)
        if tran_type == "Expense" and self.budget_warning_enabled:
             import datetime
             today = datetime.date.today()
             spent, budget, exceeded = db.check_budget_status(self.user_id, today.month, today.year)
             if exceeded:
                 from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
                 MDSnackbar(MDSnackbarText(text=f"Warning: Budget exceeded! ({spent}/{budget})")).open()
                 
        db.close()
        return True

    def open_category_menu(self):
        # Fetch categories from DB based on current type (Expense/Income)
        db = Database()
        categories = db.get_categories(self.user_id, tran_type=self.quick_add_type)
        db.close()
        
        # Format: (id, name, icon, type, color) based on get_categories
        menu_items = [
            {
                "text": cat[1],
                "leading_icon": cat[2] if cat[2] else "tag",
                "on_release": lambda x=cat[1]: self.set_category(x),
            } for cat in categories
        ]
        
        self.menu = MDDropdownMenu(
            caller=self.root.get_screen("main_screen").ids.nav_screen_manager.get_screen("home_screen").ids.btn_category,
            items=menu_items,
            width=dp(160),
            max_height=dp(240),
        )
        self.menu.open()

    def set_category(self, category):
        self.selected_category = category
        if hasattr(self, 'menu'):
            self.menu.dismiss()

    def show_date_picker(self):
        from kivymd.uix.pickers import MDModalDatePicker
        
        picker = MDModalDatePicker()
        # Ensure we bind correctly to standard KivyMD 2.0 events
        picker.bind(on_ok=self.on_home_date_ok)
        picker.bind(on_cancel=lambda x: x.dismiss())
        picker.open()

    def on_home_date_ok(self, picker):
        try:
            date_objs = picker.get_date()
            if date_objs:
                self.current_date = date_objs[0].strftime('%Y-%m-%d')
        except Exception as e:
            print(f"DEBUG: Error in on_home_date_ok: {e}")
        picker.dismiss()

    def on_date_save(self, instance, value, date_range):
        self.current_date = value.strftime('%Y-%m-%d')
        
    # --- Admin App Methods ---
    def logout_admin(self):
        self.is_admin = False
        self.root.current = "admin_login"
        
    def toggle_user_status(self, user_id, current_status):
        db = Database()
        new_status = db.toggle_user_status(user_id, current_status)
        db.close()
        return new_status

    def update_theme_colors(self, mode):
        if mode not in ["Light", "Dark"]:
            mode = "Light"
        self.theme_cls.theme_style = mode
        if mode == "Dark":
            # Dark Mode Palette
            self.mint_bg = [0.12, 0.12, 0.12, 1]      # Dark Grey Background
            self.cream_card = [0.18, 0.18, 0.18, 1]   # Slightly lighter grey for cards
            self.text_primary = [1, 1, 1, 1]
            self.text_secondary = [0.7, 0.7, 0.7, 1]
            self.dark_charcoal = [1, 1, 1, 1]         # Map legacy to white
            self.soft_gray = [0.7, 0.7, 0.7, 1]
        else:
            # Light Mode Palette
            self.mint_bg = [1, 1, 1, 1]
            self.cream_card = [0.95, 0.95, 0.95, 1]
            self.text_primary = [0.1, 0.1, 0.1, 1]
            self.text_secondary = [0.4, 0.4, 0.4, 1]
            self.dark_charcoal = [0.1, 0.1, 0.1, 1]
            self.soft_gray = [0.4, 0.4, 0.4, 1]

    def toggle_theme(self, active):
        mode = "Dark" if active else "Light"
        self.update_theme_colors(mode)
        # Save to DB if logged in
        if self.user_id:
            db = Database()
            db.set_user_theme(self.user_id, mode)
            db.close()

if __name__ == "__main__":
    ZenFinanceApp().run()
 
