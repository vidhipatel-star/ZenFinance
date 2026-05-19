from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
import sqlite3

class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=40,
            spacing=20
        )

        layout.add_widget(Label(text="LOGIN", font_size=26))

        self.username = TextInput(hint_text="Username")
        self.password = TextInput(hint_text="Password", password=True)
        self.msg = Label(color=(1,0,0,1))

        login_btn = Button(text="Login")
        login_btn.bind(on_press=self.login)

        layout.add_widget(self.username)
        layout.add_widget(self.password)
        layout.add_widget(login_btn)
        layout.add_widget(self.msg)

        self.add_widget(layout)

    def login(self, instance):
        conn = sqlite3.connect("expense.db")
        cur = conn.cursor()

        u = self.username.text
        p = self.password.text

        # Admin check
        cur.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (u, p)
        )
        if cur.fetchone():
            self.manager.current = "admin_dashboard"
            conn.close()
            return

        # User check
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=? AND active=1",
            (u, p)
        )
        if cur.fetchone():
            self.manager.current = "user_home"
            conn.close()
            return

        self.msg.text = "Invalid Username or Password"
        conn.close()
