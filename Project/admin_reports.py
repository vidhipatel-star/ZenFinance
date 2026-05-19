from kivymd.uix.screen import MDScreen
from database import Database
from kivymd.app import MDApp
import csv
import os
import datetime
from dateutil.relativedelta import relativedelta

class AdminReportsScreen(MDScreen):
    current_period = "All Time"
    
    def on_enter(self):
        self.set_period("This Month")

    def set_period(self, period):
        self.current_period = period
        self.ids.lbl_report_title.text = f"Report: {period}"
        
        today = datetime.date.today()
        start_date = None
        end_date = None
        
        if period == "This Month":
            start_date = today.replace(day=1).strftime("%Y-%m-%d")
            end_date = ((today.replace(day=1) + relativedelta(months=1)) - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        elif period == "Last Month":
            start_date = (today.replace(day=1) - relativedelta(months=1)).strftime("%Y-%m-%d")
            end_date = (today.replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        elif period == "This Year":
            start_date = today.replace(month=1, day=1).strftime("%Y-%m-%d")
            end_date = today.replace(month=12, day=31).strftime("%Y-%m-%d")
            
        self.generate_report_data(start_date, end_date)

    def generate_report_data(self, start_date, end_date):
        db = Database()
        
        # Admin report query: get all expenses/income for all users in range
        if start_date and end_date:
            query = "SELECT amount, type, category, date, user_id FROM expenses WHERE date BETWEEN ? AND ?"
            params = (start_date, end_date)
        else:
            query = "SELECT amount, type, category, date, user_id FROM expenses"
            params = ()
            
        rows = db.conn.execute(query, params).fetchall()
        
        income = sum(r[0] for r in rows if r[1] == 'Income')
        expense = sum(r[0] for r in rows if r[1] == 'Expense')
        
        db.close()
        
        self.ids.val_income.text = f"₹{income:,.2f}"
        self.ids.val_expense.text = f"₹{expense:,.2f}"
        self.report_rows = rows # Store for export

    def download_report(self):
        """Export current report to CSV"""
        if not hasattr(self, 'report_rows') or not self.report_rows:
            return
            
        import os
        downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.exists(downloads_path):
            downloads_path = os.path.expanduser("~")
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Admin_Report_{self.current_period.replace(' ', '_')}_{timestamp}.csv"
        filepath = os.path.join(downloads_path, filename)
        
        try:
            with open(filepath, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Date', 'Type', 'Category', 'User ID', 'Amount (₹)'])
                for r in self.report_rows:
                    # r: amount, type, category, date, user_id
                    writer.writerow([r[3], r[1], r[2], r[4], r[0]])
            
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            MDSnackbar(MDSnackbarText(text=f"Report saved to Downloads: {filename}")).open()
        except Exception as e:
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            MDSnackbar(MDSnackbarText(text=f"Export error: {str(e)}")).open()
