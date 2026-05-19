from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.properties import StringProperty, BooleanProperty

class SettingsSectionTitle(Label):
    pass

class SettingsItem(BoxLayout):
    title = StringProperty("")
    subtitle = StringProperty("")
    icon = StringProperty("")

class SettingsSwitchItem(SettingsItem):
    active = BooleanProperty(False)

class SettingsArrowItem(SettingsItem):
    pass

class SettingsScreen(Screen):
    pass
