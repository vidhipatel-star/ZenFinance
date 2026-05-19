from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp
from database import Database

class AdminLoginScreen(MDScreen):
    def do_admin_login(self, username, password):
        if not username or not password:
            self.ids.error_label.text = "All fields required"
            return
            
        db = Database()
        success, result = db.authenticate_admin(username, password)
        db.close()
        
        if success:
            app = MDApp.get_running_app()
            # Set admin session/flag if needed
            app.is_admin = True
            app.username = result[1] # username
            self.manager.current = "admin_dashboard"
            self.ids.error_label.text = ""
            # Clear fields
            self.ids.admin_user.text = ""
            self.ids.admin_pass.text = ""
        else:
            self.ids.error_label.text = "Invalid Admin Credentials"
