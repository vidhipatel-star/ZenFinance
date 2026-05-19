from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
import datetime
from database import Database

class HomeScreen(MDScreen):
    def on_enter(self):
        # Defer update until the next frame to ensure ids are ready
        Clock.schedule_once(self.update_dashboard)

    def update_dashboard(self, dt=0):
        if 'lbl_total_today' not in self.ids:
            return
            
        app = MDApp.get_running_app()
        db = Database()
        
        # Today's Combined Stats
        today_expense = db.get_total_expenses(app.current_date, app.user_id)
        today_income = db.get_total_income(app.current_date, app.user_id)
        
        self.ids.lbl_total_today.text = f"₹{today_expense:,.2f}"
        
        # Monthly Combined Stats
        today = datetime.date.today()
        month_expense = db.get_monthly_expenses(app.user_id, today.month, today.year)
        month_income = db.get_monthly_income(app.user_id, today.month, today.year)
        net_balance = month_income - month_expense
        
        if 'lbl_monthly' in self.ids:
            self.ids.lbl_monthly.text = f"₹{month_expense:,.2f}"
        if 'lbl_monthly_income' in self.ids:
            self.ids.lbl_monthly_income.text = f"₹{month_income:,.2f}"
        if 'lbl_net_balance' in self.ids:
            self.ids.lbl_net_balance.text = f"₹{net_balance:,.2f}"
            self.ids.lbl_net_balance.text_color = (0.2, 0.7, 0.3, 1) if net_balance >= 0 else (0.9, 0.2, 0.2, 1)
            
        # Recent Transactions List
        expenses = db.get_expenses(user_id=app.user_id)
        db.close()
        
        if 'lbl_trans_count' in self.ids:
            self.ids.lbl_trans_count.text = f"{len(expenses)}"
            
        # x format: (id, amount, category, date, note, user_id, type)
        self.ids.rv_expenses.data = [
            {
                "icon_name": app.category_icons.get(x[2], "cash-plus" if x[6] == 'Income' else "cash-minus"),
                "text": f"{x[2]} - ₹{x[1]:,.2f}",
                "secondary_text": f"{x[3]} | {x[4] if x[4] else x[6]}",
                "expense_id": x[0]
            } for x in expenses[:5] # Show last 5
        ]
