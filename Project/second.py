from kivymd.app import MDApp
from kivymd.uix.screen import Screen
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.dialog import MDDialog

class LoginApp(MDApp):
    def build(self):
        self.screen = Screen()

        # Username field
        self.username = MDTextField(
            hint_text="Username",
            pos_hint={"center_x": 0.5, "center_y": 0.6},
            size_hint_x=0.8
        )
        self.screen.add_widget(self.username)

        # Password field
        self.password = MDTextField(
            hint_text="Password",
            password=True,
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            size_hint_x=0.8
        )
        self.screen.add_widget(self.password)

        # Login button
        self.login_button = MDRaisedButton(
            text="Login",
            pos_hint={"center_x": 0.5, "center_y": 0.4},
            on_release=self.validate_credentials
        )
        self.screen.add_widget(self.login_button)

        return self.screen

    def validate_credentials(self, instance):
        user = self.username.text
        pwd = self.password.text

        if user == "admin" and pwd == "1234":
            self.show_dialog("Success", "Login Successful!")
        else:
            self.show_dialog("Error", "Invalid Username or Password")

    def show_dialog(self, title, text):
        dialog = MDDialog(title=title, text=text, size_hint=(0.7, 0.3))
        dialog.open()

if __name__ == "__main__":
    LoginApp().run()
