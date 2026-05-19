from kivymd.app import MDApp
from kivymd.uix.label import MDLabel
from kivy.clock import Clock

class TestApp(MDApp):
    def build(self):
        return MDLabel(text="Test")

    def on_start(self):
        print("Font Styles:", self.theme_cls.font_styles)
        self.stop()

if __name__ == "__main__":
    TestApp().run()
