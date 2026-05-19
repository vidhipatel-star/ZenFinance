from kivymd.app import MDApp
from kivymd.uix.label import MDLabel
from kivymd.uix.screen import MDScreen

class TestApp(MDApp):
    def build(self):
        return MDScreen()

    def on_start(self):
        lbl = MDLabel()
        print("ROLE:", lbl.role)
        print("STYLE:", lbl.font_style)
        self.stop()

if __name__ == "__main__":
    TestApp().run()
