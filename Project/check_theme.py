from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen

class TestApp(MDApp):
    def build(self):
        return MDScreen()

    def on_start(self):
        print("HEADLINE KEYS:", list(self.theme_cls.font_styles['Headline'].keys()) if isinstance(self.theme_cls.font_styles['Headline'], dict) else "Not a dict")
        self.stop()

if __name__ == "__main__":
    TestApp().run()
