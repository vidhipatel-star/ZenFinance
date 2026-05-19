from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp
from kivymd.uix.list import MDListItem, MDListItemLeadingIcon, MDListItemHeadlineText, MDListItemSupportingText, MDListItemTrailingIcon
from kivymd.uix.dialog import (
    MDDialog,
    MDDialogHeadlineText,
    MDDialogSupportingText,
    MDDialogButtonContainer,
    MDDialogContentContainer,
)
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.textfield import MDTextField, MDTextFieldHintText
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivy.properties import StringProperty
from database import Database
from kivy.uix.behaviors import ButtonBehavior

class ClickableTrailingIcon(ButtonBehavior, MDListItemTrailingIcon):
    pass

class ManageCategoriesScreen(MDScreen):
    selected_type = StringProperty("Expense")

    def on_enter(self):
        self.load_categories()

    def load_categories(self, t=None):
        if t: self.selected_type = t
        
        # Update Main Screen Tabs Styling
        app = MDApp.get_running_app()
        if hasattr(self.ids, 'btn_tab_expense'):
            if self.selected_type == "Expense":
                self.ids.btn_tab_expense.style = "tonal"
                self.ids.btn_tab_expense.md_bg_color = (1, 0.9, 0.9, 1)
                self.ids.btn_tab_expense.children[0].text_color = [0.9, 0.2, 0.2, 1]
                
                self.ids.btn_tab_income.style = "outlined"
                self.ids.btn_tab_income.md_bg_color = (0, 0, 0, 0)
                self.ids.btn_tab_income.children[0].text_color = [0.2, 0.7, 0.3, 1] 
            else:
                self.ids.btn_tab_income.style = "tonal"
                self.ids.btn_tab_income.md_bg_color = (0.9, 1, 0.9, 1)
                self.ids.btn_tab_income.children[0].text_color = [0.2, 0.7, 0.3, 1]
                
                self.ids.btn_tab_expense.style = "outlined"
                self.ids.btn_tab_expense.md_bg_color = (0, 0, 0, 0)
                self.ids.btn_tab_expense.children[0].text_color = [0.9, 0.2, 0.2, 1]
        
        self.ids.list_container.clear_widgets()
        app = MDApp.get_running_app()
        db = Database()
        # Fetch categories from correct table based on selected_type
        categories = db.get_categories(app.user_id, scope='user', tran_type=self.selected_type)
        db.close()

        for cat in categories:
            item = MDListItem(
                height="72dp"
            )
            
            icon = MDListItemLeadingIcon(
                icon=cat[2],
            )
            
            text_box = MDListItemHeadlineText(
                text=cat[1]
            )
            
            sub_text = MDListItemSupportingText(
                text=cat[3] 
            )
            
            # Use custom ClickableTrailingIcon
            delete_icon = ClickableTrailingIcon(
                icon="delete",
                on_release=lambda x, i=cat[0]: self.confirm_delete(i)
            )

            item.add_widget(icon)
            item.add_widget(text_box)
            item.add_widget(sub_text)
            item.add_widget(delete_icon)
            
            self.ids.list_container.add_widget(item)

    def show_add_dialog(self):
        # 1. Main Layout
        self.dialog_content = MDBoxLayout(
            orientation="vertical",
            spacing="16dp",
            adaptive_height=True,
            padding=[0, "10dp", 0, 0]
        )
        
        # 2. Category Name
        self.field_name = MDTextField(
            mode="outlined",
        )
        self.field_name.add_widget(MDTextFieldHintText(text="Category Name"))
        self.dialog_content.add_widget(self.field_name)
        
        # 3. Type Selection (Buttons)
        type_label = MDLabel(text="Transaction Type", role="medium", adaptive_height=True, theme_text_color="Custom", text_color=[0.5, 0.5, 0.5, 1])
        self.dialog_content.add_widget(type_label)
        
        type_box = MDBoxLayout(
            orientation="horizontal",
            spacing="8dp",
            adaptive_height=True,
            padding=[0, "4dp", 0, "4dp"]
        )
        self.cat_type = "Expense"
        
        # Expense Button
        self.btn_expense = MDButton(
            style="tonal",
            size_hint_x=0.5,
            theme_bg_color="Custom",
            md_bg_color=(1, 0.9, 0.9, 1),
            on_release=lambda x: self.set_cat_type("Expense")
        )
        self.btn_expense.add_widget(MDButtonText(text="EXPENSE", theme_text_color="Custom", text_color=[0.9, 0.2, 0.2, 1]))
        
        # Income Button
        self.btn_income = MDButton(
            style="outlined",
            size_hint_x=0.5,
            theme_bg_color="Custom",
            md_bg_color=(0, 0, 0, 0),
            on_release=lambda x: self.set_cat_type("Income")
        )
        self.btn_income.add_widget(MDButtonText(text="INCOME", theme_text_color="Custom", text_color=[0.2, 0.7, 0.3, 1]))
        
        type_box.add_widget(self.btn_expense)
        type_box.add_widget(self.btn_income)
        self.dialog_content.add_widget(type_box)
        
        # 4. Color Selection
        color_label = MDLabel(text="Select Color", role="medium", adaptive_height=True, theme_text_color="Custom", text_color=[0.5, 0.5, 0.5, 1])
        self.dialog_content.add_widget(color_label)
        
        self.selected_color = "0,0,0,1"
        self.colors = [
            ("0.9,0.3,0.3,1"), # Red
            ("0.2,0.7,0.3,1"), # Green
            ("0.2,0.4,0.8,1"), # Blue
            ("0.9,0.6,0.2,1"), # Orange
            ("0.6,0.3,0.6,1"), # Purple
            ("0.5,0.5,0.5,1"), # Gray
        ]
        
        from kivymd.uix.gridlayout import MDGridLayout
        from kivymd.uix.button import MDIconButton
        
        grid = MDGridLayout(cols=6, adaptive_height=True, spacing="8dp")
        self.color_buttons = []
        
        for color_str in self.colors:
            rgba = [float(x) for x in color_str.split(',')]
            btn = MDIconButton(
                icon="circle",
                theme_text_color="Custom",
                text_color=rgba,
                on_release=lambda x, c=color_str: self.set_cat_color(c)
            )
            self.color_buttons.append((btn, color_str))
            grid.add_widget(btn)
            
        self.dialog_content.add_widget(grid)

        # 5. Dialog
        from kivymd.uix.dialog import MDDialogContentContainer
        
        self.dialog = MDDialog(
            MDDialogHeadlineText(text="Add Category"),
            MDDialogContentContainer(
                self.dialog_content,
                orientation="vertical",
            ),
            MDDialogButtonContainer(
                MDButton(MDButtonText(text="CANCEL"), style="text", on_release=lambda x: self.dialog.dismiss()),
                MDButton(MDButtonText(text="SAVE"), style="text", on_release=self.save_category),
                spacing="8dp",
            ),
        )
        self.dialog.open()
        
    def set_cat_type(self, t):
        self.cat_type = t
        app = MDApp.get_running_app()
        
        if t == "Expense":
            self.btn_expense.style = "tonal"
            self.btn_expense.md_bg_color = (1, 0.9, 0.9, 1)
            self.btn_expense.children[0].text_color = [0.9, 0.2, 0.2, 1]
            
            self.btn_income.style = "outlined"
            self.btn_income.md_bg_color = (0, 0, 0, 0)
            self.btn_income.children[0].text_color = app.theme_cls.primaryColor
        else:
            self.btn_income.style = "tonal"
            self.btn_income.md_bg_color = (0.9, 1, 0.9, 1)
            self.btn_income.children[0].text_color = [0.2, 0.7, 0.3, 1]
            
            self.btn_expense.style = "outlined"
            self.btn_expense.md_bg_color = (0, 0, 0, 0)
            self.btn_expense.children[0].text_color = app.theme_cls.primaryColor

    def set_cat_color(self, color):
        self.selected_color = color
        for btn, c_str in self.color_buttons:
            if c_str == color:
                btn.icon = "check-circle"
            else:
                btn.icon = "circle"

    def save_category(self, instance):
        name = self.field_name.text.strip()
        if not name: return

        app = MDApp.get_running_app()
        db = Database()
        # Assuming 'shape' is a default icon name for now
        icon_name = "shape" 
        color_str = self.selected_color
        tran_type = self.cat_type # Use self.cat_type for the new category's type

        # The provided snippet implies an 'original_data' check for update vs add.
        # Since 'show_add_dialog' only prepares for adding, we'll assume 'original_data' is None
        # and proceed with adding. If editing functionality is added later, this logic would expand.
        original_data = None # Placeholder, as current UI only supports adding

        if original_data:
            # Update (not currently implemented in show_add_dialog's flow)
            # This part of the snippet is for future expansion if editing is added.
            # For now, it won't be reached.
            db.update_category(original_data["id"], name, icon_name, color_str, tran_type=tran_type)
            msg = "Category updated successfully!"
        else:
            # Add
            success, msg = db.add_category(name, icon_name, color_str, tran_type=tran_type, user_id=app.user_id)
            
        db.close()
        
        self.dialog.dismiss()
        self.load_categories()
        
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
        MDSnackbar(MDSnackbarText(text=msg)).open()

    def confirm_delete(self, cat_id):
        self.delete_cat_id = cat_id
        self.dialog_delete = MDDialog(
            MDDialogHeadlineText(
                text="Delete Category?",
            ),
            MDDialogSupportingText(
                text="This will remove the category from selection.",
            ),
            MDDialogButtonContainer(
                MDButton(
                    MDButtonText(text="CANCEL"),
                    style="text",
                    on_release=lambda x: self.dialog_delete.dismiss()
                ),
                MDButton(
                    MDButtonText(text="DELETE"),
                    style="text",
                    theme_text_color="Error",
                    on_release=self.delete_category
                ),
                spacing="8dp",
            ),
        )
        self.dialog_delete.open()

    def delete_category(self, instance):
        self.dialog_delete.dismiss()
        db = Database()
        db.delete_category(self.delete_cat_id)
        db.close()
        self.load_categories()

    def go_back(self):
        app = MDApp.get_running_app()
        app.switch_screen("settings_screen")
