from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen

class TestApp(MDApp):
    def build(self):
        return MDScreen()

    def on_start(self):
        with open("attrs.log", "w", encoding="utf-8") as f:
            f.write(str(dir(self.theme_cls)))
        self.stop()

if __name__ == "__main__":
    TestApp().run()
