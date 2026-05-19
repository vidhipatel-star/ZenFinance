from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
import datetime
from database import Database

from kivy.properties import StringProperty, ListProperty
from kivymd.uix.menu import MDDropdownMenu
from kivy.metrics import dp
from database import Database
import calendar

class AnalysisScreen(MDScreen):
    selected_year = StringProperty(str(datetime.date.today().year))
    selected_month = StringProperty(datetime.date.today().strftime("%B"))
    selected_month_num = StringProperty(datetime.date.today().strftime("%m"))
    selected_type = StringProperty("Expense") # "Expense", "Income", "Comparison"
    legend_data = ListProperty([]) # List of dictionaries: {"color": [...], "category": "...", "amount": "..."}

    def on_enter(self):
        Clock.schedule_once(self.update_charts)

    def select_year(self):
        current_year = datetime.date.today().year
        menu_items = [
            {
                "text": str(current_year - i),
                "on_release": lambda x=str(current_year - i): self.set_year(x),
            } for i in range(5)
        ]
        self.year_menu = MDDropdownMenu(
            caller=self.ids.btn_year,
            items=menu_items,
            width=dp(100),
        )
        self.year_menu.open()

    def set_year(self, year):
        self.selected_year = year
        self.year_menu.dismiss()
        self.update_charts()

    def select_month(self):
        menu_items = [
            {
                "text": calendar.month_name[i],
                "on_release": lambda x=calendar.month_name[i], m=str(i).zfill(2): self.set_month(x, m),
            } for i in range(1, 13)
        ]
        self.month_menu = MDDropdownMenu(
            caller=self.ids.btn_month,
            items=menu_items,
            width=dp(150),
        )
        self.month_menu.open()

    def set_month(self, month_name, month_num):
        self.selected_month = month_name
        self.selected_month_num = month_num
        self.month_menu.dismiss()
        self.update_charts()

    def set_type(self, t):
        self.selected_type = t
        self.update_charts()

    def update_charts(self, dt=0):
        if 'pie_chart' not in self.ids:
            return
            
        app = MDApp.get_running_app()
        db = Database()
        
        if self.selected_type == "Comparison":
            # Show Bar Chart Comparison
            self.ids.chart_manager.current = "bar_view"
            # We need to fetch data for the selected month to compare? 
            # Or show monthly trend? The user asked for Income vs Expense comparison.
            # Let's show a bar chart comparison for the selected month.
            expenses = db.get_filtered_expenses(app.user_id, "Expense", self.selected_year, self.selected_month_num)
            income = db.get_filtered_expenses(app.user_id, "Income", self.selected_year, self.selected_month_num)
            
            total_exp = sum(x[1] for x in expenses)
            total_inc = sum(x[1] for x in income)
            
            self.ids.bar_chart.data = [("Income", total_inc), ("Expense", total_exp)]
            self.ids.bar_chart.update_chart()
            self.legend_data = [] # No legend for comparison bar? Or custom?
            db.close()
            return
        else:
            self.ids.chart_manager.current = "pie_view"
            
        # Fetch filtered data for the selected month/year/type
        transactions = db.get_filtered_expenses(
            app.user_id, 
            tran_type=self.selected_type, 
            year=self.selected_year, 
            month=self.selected_month_num
        )
        db.close()

        # Aggregate data by category
        cat_data = {}
        for x in transactions:
            cat = x[2]
            cat_data[cat] = cat_data.get(cat, 0) + x[1]
        
        self.ids.pie_chart.data = cat_data
        self.ids.pie_chart.update_chart()

        # Prepare legend data
        colors = [
            (0.85, 0.95, 0.9, 1), # Pastel Mint (matches ZenPieChart)
            (1.0, 0.95, 0.7, 1), # Muted Yellow
            (0.8, 0.8, 0.8, 1), # Light Gray
            (0.6, 0.8, 0.75, 1), # Soft Teal
            (1.0, 0.9, 0.8, 1), # Soft Peach/Cream
            (0.9, 0.9, 0.95, 1)  # Soft Blue/Gray
        ]
        
        legend_list = []
        total_period = sum(cat_data.values())
        for i, (cat, val) in enumerate(cat_data.items()):
            percent = (val / total_period * 100) if total_period > 0 else 0
            legend_list.append({
                "color": colors[i % len(colors)],
                "category": cat,
                "amount": f"${val:.2f}",
                "percent": f"{percent:.1f}%"
            })
        self.legend_data = legend_list
