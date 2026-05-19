from kivymd.uix.screen import MDScreen
from kivymd.uix.screen import MDScreen
from kivymd.uix.list import MDListItem, MDListItemLeadingIcon, MDListItemTrailingIcon, MDListItemHeadlineText, MDListItemSupportingText, MDListItemTertiaryText
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import StringProperty, ColorProperty, ObjectProperty, ListProperty
from database import Database
from kivymd.app import MDApp
from kivymd.uix.dialog import MDDialog, MDDialogHeadlineText, MDDialogButtonContainer, MDDialogSupportingText
from kivymd.uix.button import MDButton, MDButtonText, MDIconButton
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.metrics import dp
from kivy.utils import get_color_from_hex

class CategoryDialogContent(MDBoxLayout):
    selected_color = ColorProperty((0, 0, 0, 1))
    selected_type = StringProperty("Expense")
    
    def set_color(self, color_tuple):
        self.selected_color = color_tuple
        
    def set_type(self, type_name):
        self.selected_type = type_name

class ColorSwatch(MDIconButton):
    color_val = ColorProperty((0, 0, 0, 1))

class ClickableTrailingIcon(ButtonBehavior, MDListItemTrailingIcon):
    pass

class AdminCategoryItem(MDListItem):
    name = StringProperty()
    icon = StringProperty()
    cat_type = StringProperty()
    cat_id = StringProperty()
    color = ColorProperty((0, 0, 0, 1))
    
    def edit_category(self):
        app = MDApp.get_running_app()
        screen = app.root.get_screen("admin_dashboard").ids.admin_screen_manager.get_screen("admin_categories")
        cat_data = {
            "id": self.cat_id,
            "name": self.name,
            "icon": self.icon,
            "color": self.color,
            "type": self.cat_type
        }
        screen.show_edit_dialog(cat_data)

    def delete_category_confirm(self):
        app = MDApp.get_running_app()
        screen = app.root.get_screen("admin_dashboard").ids.admin_screen_manager.get_screen("admin_categories")
        screen.show_delete_dialog(self.cat_id)

class AdminCategoriesScreen(MDScreen):
    dialog = None
    selected_type = StringProperty("Expense")
    
    def on_enter(self):
        self.load_categories()
        
    def load_categories(self, t=None):
        if t: self.selected_type = t
        db = Database()
        # Fetch from correct table based on selected_type
        cats = db.get_categories(scope='admin', tran_type=self.selected_type)
        db.close()
        
        display_data = []
        for c in cats:
            # c: id, name, icon, type, color
            # Handle color parsing (it might be stored as string "r,g,b,a" or hex depending on how we save, 
            # but let's assume string for now based on previous steps)
            color_str = c[4]
            try:
                if isinstance(color_str, str) and "," in color_str:
                    color = tuple(map(float, color_str.split(",")))
                else: 
                     color = (0, 0, 0, 1) # Default
            except:
                color = (0, 0, 0, 1)

            display_data.append({
                "name": c[1],
                "icon": c[2],
                "cat_type": c[3],
                "color": color, 
                "cat_id": str(c[0])
            })
        self.ids.rv_categories.data = display_data

    # --- Add/Edit Dialog ---
    def show_dialog(self, title, cat_data=None):
        self.dialog_content = CategoryDialogContent()
        
        # Pre-fill if editing
        if cat_data:
            self.dialog_content.ids.field_name.text = cat_data["name"]
            self.dialog_content.ids.field_icon.text = cat_data["icon"]
            self.dialog_content.selected_color = cat_data["color"]
            
            # Set type
            c_type = cat_data.get("type", "Expense")
            self.dialog_content.set_type(c_type)
        else:
             # Default
             self.dialog_content.set_type("Expense")
        
        from kivymd.uix.dialog import MDDialogContentContainer

        self.dialog = MDDialog(
            MDDialogHeadlineText(text=title),
            MDDialogContentContainer(
                self.dialog_content,
                orientation="vertical",
            ),
            MDDialogButtonContainer(
                MDButton(
                    MDButtonText(text="CANCEL"),
                    style="text",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDButton(
                    MDButtonText(text="SAVE"),
                    style="text",
                    on_release=lambda x: self.save_category(cat_data)
                ),
                spacing="8dp",
            )
        )
        self.dialog.open()

    def show_add_dialog(self):
        self.show_dialog("Add Category", None)
        
    def show_edit_dialog(self, cat_data):
        self.show_dialog("Edit Category", cat_data)

    def save_category(self, original_data=None):
        name = self.dialog_content.ids.field_name.text
        icon_name = self.dialog_content.ids.field_icon.text
        color = self.dialog_content.selected_color
        # Convert color tuple to string for DB
        color_str = ",".join(map(str, color))
        
        cat_type = self.dialog_content.selected_type
        
        if not name: return
        
        db = Database()
        if original_data:
            # Update
            db.update_category(original_data["id"], name, icon_name, color_str, tran_type=cat_type)
        else:
            # Add
            db.add_category(name, icon_name, color_str, tran_type=cat_type)
            
        db.close()
        self.dialog.dismiss()
        self.load_categories()

    # --- Delete Logic ---
    def show_delete_dialog(self, cat_id):
        self.confirm_dialog = MDDialog(
            MDDialogHeadlineText(text="Delete Category?"),
            MDDialogSupportingText(text="This cannot be undone."),
            MDDialogButtonContainer(
                 MDButton(
                    MDButtonText(text="CANCEL"),
                    style="text",
                    on_release=lambda x: self.confirm_dialog.dismiss()
                ),
                MDButton(
                    MDButtonText(text="DELETE", theme_text_color="Error"),
                    style="text",
                    on_release=lambda x: self.do_delete(cat_id)
                ),
                spacing="8dp",
            )
        )
        self.confirm_dialog.open()

    def do_delete(self, cat_id):
        self.confirm_dialog.dismiss()
        db = Database()
        db.delete_category(cat_id, tran_type=self.selected_type)
        db.close()
        self.load_categories()
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(MDSnackbarText(text="Category deleted")).open()
