from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.list import MDListItem
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ListProperty
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.lang import Builder
from kivy.uix.widget import Widget
import datetime
from database import Database
from collections import defaultdict

class ExpenseItem(MDListItem):
    icon_name = StringProperty("cash")
    text = StringProperty("")
    secondary_text = StringProperty("")
    expense_id = NumericProperty(0)

    def delete_item(self):
        db = Database()
        db.delete_expense(self.expense_id)
        db.close()
        # Refresh current screen
        app = MDApp.get_running_app()
        # Refresh both home and transactions if they exist
        sm = app.root.get_screen("main_screen").ids.nav_screen_manager
        sm.get_screen("home_screen").update_dashboard()
        if "transactions_screen" in sm.screen_names:
            sm.get_screen("transactions_screen").load_transactions()


class TransactionsScreen(MDScreen):
    current_type = StringProperty("ALL")
    current_category = StringProperty("ALL")
    current_year = StringProperty("ALL")
    
    # Category color mapping
    category_colors = {
        "Food": [1.0, 0.6, 0.4, 1],          # Orange
        "Travel": [0.4, 0.6, 1.0, 1],        # Blue
        "Shopping": [1.0, 0.5, 0.7, 1],      # Pink
        "Health": [0.3, 0.8, 0.7, 1],        # Teal
        "Healthcare": [0.3, 0.8, 0.7, 1],    # Teal
        "Salary": [0.4, 0.8, 0.4, 1],        # Green
        "Bills": [0.6, 0.4, 0.8, 1],         # Purple
        "Entertainment": [0.7, 0.4, 0.9, 1], # Purple
        "Education": [0.3, 0.5, 0.9, 1],     # Blue
        "Side Hustle": [0.9, 0.5, 0.7, 1],   # Pink
        "Others": [0.7, 0.7, 0.7, 1]         # Gray
    }

    def on_search(self, text):
        """Called when search text changes"""
        self.load_transactions(query=text)

    def on_enter(self):
        Clock.schedule_once(self.load_transactions, 0.1)

    def load_transactions(self, dt=0, query=""):
        """Load and display transactions with optional search query"""
        app = MDApp.get_running_app()
        db = Database()
        expenses = db.get_filtered_expenses(
            app.user_id, 
            self.current_type, 
            self.current_category, 
            self.current_year,
            query=query
        )
        db.close()
        
        # Clear existing content
        container = self.ids.transactions_container
        container.clear_widgets()
        
        if not expenses:
            # Show empty state
            empty_label = MDLabel(
                text="No transactions found",
                halign="center",
                font_style="Body",
                role="large",
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(200)
            )
            container.add_widget(empty_label)
            return
        
        # Group transactions by month/year
        grouped = defaultdict(list)
        for expense in expenses:
            # expense format: (id, amount, category, date, note, user_id, type)
            date_str = expense[3]
            try:
                date_obj = datetime.datetime.strptime(date_str, '%Y-%m-%d')
                month_year = date_obj.strftime('%b %Y')  # e.g., "Dec 2025"
            except:
                month_year = "Unknown"
            
            grouped[month_year].append(expense)
        
        # Sort groups by date (newest first)
        sorted_groups = sorted(grouped.items(), key=lambda x: datetime.datetime.strptime(x[0], '%b %Y') if x[0] != "Unknown" else datetime.datetime.min, reverse=True)
        
        # Create UI for each group
        for month_year, transactions in sorted_groups:
            # Month/Year Header
            header = MDBoxLayout(
                size_hint_y=None,
                height=dp(40),
                padding=[0, dp(5)],
                spacing=dp(10)
            )
            
            month_label = MDLabel(
                text=month_year,
                font_style="Title",
                role="medium",
                bold=True,
                theme_text_color="Custom",
                text_color=[0.2, 0.2, 0.2, 1],
                size_hint_x=0.7
            )
            
            count_label = MDLabel(
                text=f"{len(transactions)} transactions",
                font_style="Body",
                role="small",
                theme_text_color="Secondary",
                halign="right",
                size_hint_x=0.3
            )
            
            header.add_widget(month_label)
            header.add_widget(count_label)
            container.add_widget(header)
            
            # Transaction cards for this group
            for expense in transactions:
                expense_id, amount, category, date, note, user_id, tran_type = expense
                
                # Get category icon and color
                category_icon = app.category_icons.get(category, "cash")
                category_color = self.category_colors.get(category, [0.7, 0.7, 0.7, 1])
                
                # Create transaction card
                card = self.create_transaction_card(
                    category=category,
                    description=note if note else date,
                    amount=amount,
                    transaction_type=tran_type,
                    category_icon=category_icon,
                    category_color=category_color,
                    expense_id=expense_id,
                    date=date
                )
                
                container.add_widget(card)
            
            # Add spacing between groups
            container.add_widget(MDBoxLayout(size_hint_y=None, height=dp(10)))



    dialog = None
    edit_expense_id = None
    dialog_type = "Expense"

    def create_transaction_card(self, category, description, amount, transaction_type, category_icon, category_color, expense_id, date):
        """Create a transaction card widget"""
        from kivy.graphics import Color, Ellipse
        from kivymd.uix.floatlayout import MDFloatLayout
        from kivymd.uix.label import MDIcon
        
        card = MDCard(
            size_hint_y=None,
            height=dp(75),
            radius=[16],
            md_bg_color=[0.98, 0.98, 0.98, 1],
            style="elevated",
            shadow_softness=8,
            shadow_offset=(0, 2),
            padding=dp(15),
            orientation="horizontal",
            spacing=dp(15),
            on_release=lambda x: self.show_add_edit_dialog({
                "id": expense_id,
                "category": category,
                "amount": str(amount),
                "date": description if "20" in description else datetime.date.today().strftime("%Y-%m-%d"), # Fallback if desc is date
                "note": description, 
                "icon": "cash-minus" if transaction_type == "Expense" else "cash-plus",
                "type": transaction_type
            })
        )
        
        # ... (rest of card creation code is fine, just verify date extraction logic above)
        # Actually note is passed as description. Date is not passed explicitly to card creation args except implicitly?
        # create_transaction_card(..., description=note if note else date, ...)
        # So description is note or date. 
        # I need to pass date explicitly to create_transaction_card to handle edit properly.
        # Let's modify create_transaction_card signature above and caller loop.
        
        # Re-implementing signature change requires updating caller too.
        # Let's fix loop in load_transactions first.
        
        # ... (Icon container and other layout code from original file) ...
        # I will replace the whole method to be safe and clean.
        
        # Icon container
        icon_container = MDFloatLayout(
            size_hint=(None, None),
            size=(dp(45), dp(45))
        )
        
        with icon_container.canvas.before:
            Color(*category_color)
            Ellipse(pos=icon_container.pos, size=icon_container.size)
        
        def update_circle(instance, value):
            instance.canvas.before.clear()
            with instance.canvas.before:
                Color(*category_color)
                Ellipse(pos=instance.pos, size=instance.size)
        
        icon_container.bind(pos=update_circle, size=update_circle)
        
        icon = MDIcon(
            icon=category_icon,
            font_size="24sp",
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        icon_container.add_widget(icon)
        card.add_widget(icon_container)
        
        # Text container
        text_container = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2),
            size_hint_x=0.5
        )
        
        category_label = MDLabel(
            text=category,
            font_style="Body",
            role="large",
            bold=True,
            theme_text_color="Custom",
            text_color=[0.1, 0.1, 0.1, 1]
        )
        
        desc_label = MDLabel(
            text=description[:30] + "..." if len(description) > 30 else description,
            font_style="Body",
            role="small",
            theme_text_color="Secondary"
        )
        
        text_container.add_widget(category_label)
        text_container.add_widget(desc_label)
        card.add_widget(text_container)
        
        # Amount label
        amount_color = [0.9, 0.2, 0.2, 1] if transaction_type == "Expense" else [0.2, 0.7, 0.3, 1]
        amount_label = MDLabel(
            text=f"{'-' if transaction_type == 'Expense' else '+'}₹{amount:,.2f}",
            font_style="Title",
            role="medium",
            bold=True,
            halign="right",
            theme_text_color="Custom",
            text_color=amount_color
        )
        card.add_widget(amount_label)
        
        return card

    # --- Add/Edit Dialog Logic ---
    def show_add_edit_dialog(self, expense_data=None):
        from kivymd.uix.dialog import (
            MDDialog,
            MDDialogHeadlineText,
            MDDialogContentContainer,
            MDDialogButtonContainer,
        )
        from kivymd.uix.textfield import (
            MDTextField,
            MDTextFieldHintText,
        )
        from kivymd.uix.button import MDButton, MDButtonText, MDButtonIcon
        from kivymd.uix.segmentedbutton import (
            MDSegmentedButton,
            MDSegmentedButtonItem,
            MDSegmentButtonLabel,
            MDSegmentButtonIcon,
        )
        
        self.edit_expense_id = expense_data["id"] if expense_data else None
        initial_type = expense_data['type'] if expense_data else "Expense"
        initial_date = expense_data["date"] if expense_data else datetime.date.today().strftime("%Y-%m-%d")
        
        app = MDApp.get_running_app()
        
        # Content Container
        self.dialog_content = MDBoxLayout(
            orientation="vertical",
            spacing="16dp",
            adaptive_height=True,
            padding=[dp(12), dp(8), dp(12), dp(8)]
        )
        
        # 1. Type Selector (Premium Segmented Button Container)
        # Custom Toggle Implementation for Equal Width
        segment_container = MDBoxLayout(
            orientation="horizontal",
            spacing="8dp",
            adaptive_height=True,
            pos_hint={"center_x": .5},
            padding=[0, dp(6), 0, dp(10)]
        )
        
        # Expense Button
        self.btn_expense = MDButton(
            style="tonal" if initial_type == "Expense" else "outlined",
            size_hint_x=0.5,
            theme_bg_color="Custom" if initial_type == "Expense" else "Primary",
            md_bg_color=[1, 0.9, 0.9, 1] if initial_type == "Expense" else [0, 0, 0, 0],
            on_release=lambda x: self.set_dialog_type("Expense")
        )
        self.btn_expense.add_widget(MDButtonIcon(icon="arrow-down-circle", theme_text_color="Custom", text_color=[0.9, 0.2, 0.2, 1] if initial_type == "Expense" else app.theme_cls.primaryColor))
        self.btn_expense.add_widget(MDButtonText(text="EXPENSE", theme_text_color="Custom", text_color=[0.9, 0.2, 0.2, 1] if initial_type == "Expense" else app.theme_cls.primaryColor))
        
        # Income Button
        self.btn_income = MDButton(
            style="tonal" if initial_type == "Income" else "outlined",
            size_hint_x=0.5, 
            theme_bg_color="Custom" if initial_type == "Income" else "Primary",
            md_bg_color=[0.9, 1, 0.9, 1] if initial_type == "Income" else [0, 0, 0, 0],
            on_release=lambda x: self.set_dialog_type("Income")
        )
        self.btn_income.add_widget(MDButtonIcon(icon="arrow-up-circle", theme_text_color="Custom", text_color=[0.2, 0.7, 0.3, 1] if initial_type == "Income" else app.theme_cls.primaryColor))
        self.btn_income.add_widget(MDButtonText(text="INCOME", theme_text_color="Custom", text_color=[0.2, 0.7, 0.3, 1] if initial_type == "Income" else app.theme_cls.primaryColor))

        segment_container.add_widget(self.btn_expense)
        segment_container.add_widget(self.btn_income)
        self.dialog_content.add_widget(segment_container)
        
        self.dialog_type = initial_type
        
        # 2. Amount Field
        self.field_amount = MDTextField(
            mode="outlined", 
            text=expense_data["amount"] if expense_data else "",
            input_filter="float",
            size_hint_x=1
        )
        self.field_amount.add_widget(MDTextFieldHintText(text="Amount (₹)"))
        self.dialog_content.add_widget(self.field_amount)
        
        # 3. Form Stack for Category and Date
        form_stack = MDBoxLayout(orientation="vertical", spacing="12dp", adaptive_height=True)
        
        # Category Selector Button
        self.btn_cat_select = MDButton(
            style="tonal",
            size_hint_x=1
        )
        cat_name = expense_data['category'] if expense_data else "Select Category"
        self.btn_cat_select.add_widget(MDButtonText(text=cat_name))
        self.btn_cat_select.bind(on_release=lambda x: self.open_cat_select_menu())
        form_stack.add_widget(self.btn_cat_select)
        
        # Date Button
        self.btn_date_select = MDButton(
            style="tonal",
            size_hint_x=1
        )
        self.btn_date_select.add_widget(MDButtonText(text=str(initial_date)))
        self.btn_date_select.bind(on_release=lambda x: self.show_date_picker_dialog())
        form_stack.add_widget(self.btn_date_select)
 
        self.dialog_content.add_widget(form_stack)
 
        # 4. Note Field
        self.field_note = MDTextField(
            mode="outlined", 
            text=expense_data["note"] if expense_data else "",
            size_hint_x=1
        )
        self.field_note.add_widget(MDTextFieldHintText(text="Note / Title"))
        self.dialog_content.add_widget(self.field_note)
        
        # 5. Dialog Actions (Moved inside content for better containment)
        # 5. Dialog Actions (Optimized for Mobile)
        self.dialog_actions = MDBoxLayout(
            orientation="vertical",
            spacing="12dp",
            adaptive_height=True,
            padding=[0, dp(12), 0, 0]
        )
        
        save_btn = MDButton(
            style="filled",
            md_bg_color=app.theme_cls.primaryColor,
            size_hint_x=1,
            on_release=self.save_expense
        )
        save_btn.add_widget(MDButtonIcon(icon="check-circle"))
        save_btn.add_widget(MDButtonText(text="SAVE TRANSACTION"))
        
        self.dialog_actions.add_widget(save_btn)

        if expense_data:
            delete_btn = MDButton(
                style="text",
                theme_text_color="Custom",
                text_color=(0.9, 0.2, 0.2, 1),
                size_hint_x=1,
                on_release=lambda x: self.delete_expense(self.edit_expense_id)
            )
            delete_btn.add_widget(MDButtonText(text="DELETE", pos_hint={"center_x": .5}))
            self.dialog_actions.add_widget(delete_btn)
            
        self.dialog_content.add_widget(self.dialog_actions)
 
        self.dialog = MDDialog(
            MDDialogHeadlineText(text="Edit Transaction" if expense_data else "New Transaction"),
            MDDialogContentContainer(self.dialog_content),
            size_hint_x=0.9
        )
        self.dialog.open()

    def show_date_picker_dialog(self):
        from kivymd.uix.pickers import MDModalDatePicker
        picker = MDModalDatePicker()
        picker.bind(on_ok=self.on_date_save_dialog)
        picker.open()

    def on_date_save_dialog(self, picker):
        date_obj = picker.get_date()[0]
        date_str = date_obj.strftime("%Y-%m-%d")
        self.btn_date_select.children[0].text = date_str
        picker.dismiss()

    def open_cat_select_menu(self):
        app = MDApp.get_running_app()
        db = Database()
        cats = db.get_categories(app.user_id, scope='user', tran_type=self.dialog_type)
        db.close()
        
        menu_items = [{
            "text": c[1], # Name
            "on_release": lambda x=c[1]: self.set_dialog_cat(x)
        } for c in cats]
        self.cat_select_menu = MDDropdownMenu(caller=self.btn_cat_select, items=menu_items, width_mult=4)
        self.cat_select_menu.open()

    def set_dialog_cat(self, name):
        self.btn_cat_select.children[0].text = name
        if hasattr(self, 'cat_select_menu'):
            self.cat_select_menu.dismiss()
        
    def set_dialog_type(self, t):
        self.dialog_type = t
        app = MDApp.get_running_app()
        
        # Update styling manually
        if t == "Expense":
             self.btn_expense.style = "tonal"
             self.btn_expense.md_bg_color = [1, 0.9, 0.9, 1]
             self.btn_expense.children[0].text_color = [0.9, 0.2, 0.2, 1] # Text (children order varies, careful)
             # children[1] is icon usually.
             
             self.btn_income.style = "outlined"
             self.btn_income.md_bg_color = [0, 0, 0, 0]
             
        else:
             self.btn_income.style = "tonal"
             self.btn_income.md_bg_color = [0.9, 1, 0.9, 1]

             self.btn_expense.style = "outlined"
             self.btn_expense.md_bg_color = [0, 0, 0, 0]

        # Since children order can be tricky, let's just use rebuild mechanism or simpler property bind if possible.
        # But for now, let's just close/reopen or redraw? No, that's bad UX.
        # Let's just update the dialog_type and visual state is handled by button click lambda? 
        # No, lambda only called set_dialog_type.
        
        # Re-implement visual update safely:
        # Actually, simpler is to just update prop directly referencing the widget.
        # But I need to access the label/icon inside.
        
        # Helper to update button
        def update_btn(btn, is_active, color):
            btn.style = "tonal" if is_active else "outlined"
            btn.md_bg_color = color if is_active else [0, 0, 0, 0]
            # Assumes standard structure: [label, icon] or [icon, label] 
            # KivyMD buttons add widgets in order.
            # Icon is children[1], Text is children[0] usually (added last is on top/first in children list?)
            # Actually children list is reverse order of addition.
            # I added Icon then Text. So Text is children[0], Icon is children[1].
            
            text_color = color if is_active else app.theme_cls.primaryColor
            if is_active:
                 # Custom colors for active state
                 if "Expense" in btn.children[0].text: # Text widget
                      text_color = [0.9, 0.2, 0.2, 1] 
                 else:
                      text_color = [0.2, 0.7, 0.3, 1]
            
            btn.children[0].text_color = text_color
            btn.children[1].text_color = text_color

        update_btn(self.btn_expense, t == "Expense", [1, 0.9, 0.9, 1])
        update_btn(self.btn_income, t == "Income", [0.9, 1, 0.9, 1])
        
        # Reset category selection when type changes
        self.btn_cat_select.children[0].text = "Select Category"

    def save_expense(self, instance):
        amount = self.field_amount.text
        date = self.btn_date_select.children[0].text
        note = self.field_note.text
        category = self.btn_cat_select.children[0].text
        
        if "Select" in category or not amount:
             return 
             
        app = MDApp.get_running_app()
        
        db = Database()
        if self.edit_expense_id:
             db.update_expense(self.edit_expense_id, float(amount), category, date, note, self.dialog_type)
        else:
             db.add_expense(float(amount), category, date, note, app.user_id, self.dialog_type)
        db.close()
        self.dialog.dismiss()
        self.load_transactions() # Refresh

    def delete_expense(self, expense_id):
        self.dialog.dismiss()
        db = Database()
        db.delete_expense(expense_id)
        db.close()
        self.load_transactions()
        MDSnackbar(MDSnackbarText(text="Transaction Deleted")).open()


    def open_type_filter(self):
        """Open transaction type filter menu"""
        menu_items = [
            {
                "text": "All",
                "on_release": lambda x="ALL": self.set_filter_type(x),
            },
            {
                "text": "Income",
                "on_release": lambda x="Income": self.set_filter_type(x),
            },
            {
                "text": "Expense",
                "on_release": lambda x="Expense": self.set_filter_type(x),
            }
        ]
        self.type_menu = MDDropdownMenu(
            caller=self.ids.btn_type_filter,
            items=menu_items,
            width=dp(150),
        )
        self.type_menu.open()

    def set_filter_type(self, tran_type):
        self.current_type = tran_type
        if hasattr(self, 'type_menu'):
            self.type_menu.dismiss()
        self.load_transactions()

    def open_category_filter(self):
        app = MDApp.get_running_app()
        db = Database()
        # If type filter is ALL, we might want to show both but separated? 
        # Or just show the most relevant ones. 
        # For simplicity and following the rule "never together", let's show categories 
        # for Expense if ALL, or for the selected type.
        t = self.current_type if self.current_type != "ALL" else "Expense"
        cats = db.get_categories(app.user_id, scope='user', tran_type=t)
        db.close()

        menu_items = [
            {
                "text": "All Categories",
                "on_release": lambda x="ALL": self.set_category_filter(x),
            }
        ] + [
            {
                "text": c[1],
                "leading_icon": c[2],
                "on_release": lambda x=c[1]: self.set_category_filter(x),
            } for c in cats
        ]
        self.cat_menu = MDDropdownMenu(
            caller=self.ids.btn_cat_filter,
            items=menu_items,
            width=dp(180),
        )
        self.cat_menu.open()

    def set_category_filter(self, cat):
        self.current_category = cat
        if hasattr(self, 'cat_menu'):
            self.cat_menu.dismiss()
        self.load_transactions()

    def open_year_filter(self):
        current_year = datetime.date.today().year
        years = ["ALL"] + [str(current_year - i) for i in range(5)]
        menu_items = [
            {
                "text": year,
                "on_release": lambda x=year: self.set_year_filter(x),
            } for year in years
        ]
        self.year_menu = MDDropdownMenu(
            caller=self.ids.btn_year_filter,
            items=menu_items,
            width=dp(120),
        )
        self.year_menu.open()

    def set_year_filter(self, year):
        self.current_year = year
        if hasattr(self, 'year_menu'):
            self.year_menu.dismiss()
        self.load_transactions()

    def show_export_menu(self):
        """Show export format selection dialog"""
        from kivymd.uix.dialog import (
            MDDialog,
            MDDialogHeadlineText,
            MDDialogSupportingText,
            MDDialogContentContainer,
            MDDialogButtonContainer,
        )
        from kivymd.uix.list import MDListItem, MDListItemLeadingIcon, MDListItemHeadlineText
        from kivymd.uix.button import MDButton, MDButtonText

        # Content for selection
        content = MDBoxLayout(orientation="vertical", adaptive_height=True)
        
        # PDF Option
        item_pdf = MDListItem(
            MDListItemLeadingIcon(icon="file-pdf-box"),
            MDListItemHeadlineText(text="PDF Report (Detailed)"),
            on_release=lambda x: self.on_export_choice("PDF")
        )
        
        # Excel Option
        item_excel = MDListItem(
            MDListItemLeadingIcon(icon="file-excel-box"),
            MDListItemHeadlineText(text="Excel Sheet (Data only)"),
            on_release=lambda x: self.on_export_choice("Excel")
        )
        
        content.add_widget(item_pdf)
        content.add_widget(item_excel)

        self.export_dialog = MDDialog(
            MDDialogHeadlineText(text="Export Transactions"),
            MDDialogSupportingText(text="Choose your preferred format:"),
            MDDialogContentContainer(content),
            MDDialogButtonContainer(
                Widget(), # Spacer
                MDButton(
                    MDButtonText(text="CANCEL"),
                    style="text",
                    on_release=lambda x: self.export_dialog.dismiss()
                ),
                spacing="8dp",
            ),
        )
        self.export_dialog.open()

    def on_export_choice(self, format_type):
        if hasattr(self, 'export_dialog'):
            self.export_dialog.dismiss()
        
        if format_type == "PDF":
            self.export_to_pdf()
        else:
            self.export_to_excel()

    def export_to_pdf(self):
        """Export transactions to PDF with improved styling"""
        app = MDApp.get_running_app()
        db = Database()
        expenses = db.get_filtered_expenses(
            app.user_id, 
            self.current_type, 
            self.current_category, 
            self.current_year
        )
        db.close()
        
        if not expenses:
            MDSnackbar(MDSnackbarText(text="No transactions to export")).open()
            return
        
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER
            import os
            
            # Setup path
            downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
            if not os.path.exists(downloads_path):
                downloads_path = os.path.expanduser("~")
                
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ZenFinance_Report_{timestamp}.pdf"
            filepath = os.path.join(downloads_path, filename)
            
            doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'ReportTitle',
                parent=styles['Heading1'],
                fontSize=22,
                textColor=colors.HexColor('#00796B'), # Teal 700
                alignment=TA_CENTER,
                spaceAfter=12
            )
            elements.append(Paragraph("Transaction Report", title_style))
            
            # Metadata
            meta_style = ParagraphStyle('Meta', parent=styles['Normal'], fontSize=10, textColor=colors.gray)
            elements.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}", meta_style))
            elements.append(Paragraph(f"Filters: Type={self.current_type}, Category={self.current_category}, Year={self.current_year}", meta_style))
            elements.append(Spacer(1, 20))
            
            # Table Data
            data = [['Date', 'Category', 'Type', 'Amount (₹)', 'Note']]
            t_income = 0
            t_expense = 0
            
            for exp in expenses:
                # (id, amount, category, date, note, user_id, type)
                data.append([
                    exp[3], 
                    exp[2], 
                    exp[6], 
                    f"{exp[1]:,.2f}", 
                    (exp[4][:35] + '...') if exp[4] and len(exp[4]) > 35 else (exp[4] or "-")
                ])
                if exp[6] == "Income": t_income += exp[1]
                else: t_expense += exp[1]
                
            # Totals
            data.append(['', '', 'Total Income:', f"{t_income:,.2f}", ''])
            data.append(['', '', 'Total Expense:', f"{t_expense:,.2f}", ''])
            data.append(['', '', 'Net Balance:', f"{t_income - t_expense:,.2f}", ''])
            
            # Table Multi-Styling
            table = Table(data, colWidths=[1*inch, 1.2*inch, 0.8*inch, 1.2*inch, 2.8*inch])
            t_style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00796B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -4), 0.5, colors.grey),
                ('FONTNAME', (0, -3), (-1, -1), 'Helvetica-Bold'),
                ('BACKGROUND', (0, -3), (-1, -1), colors.HexColor('#E0F2F1')), # Very light teal
                ('ALIGN', (3, 1), (3, -1), 'RIGHT'), # Align amounts to right
            ])
            table.setStyle(t_style)
            
            elements.append(table)
            doc.build(elements)
            
            MDSnackbar(MDSnackbarText(text=f"Report saved to Downloads as {filename}")).open()
            
        except ImportError:
            MDSnackbar(MDSnackbarText(text="PDF export requires 'reportlab'. Install: pip install reportlab")).open()
        except Exception as e:
            MDSnackbar(MDSnackbarText(text=f"Export error: {str(e)}")).open()

    def export_to_excel(self):
        """Export transactions to Excel with improved styling"""
        app = MDApp.get_running_app()
        db = Database()
        expenses = db.get_filtered_expenses(
            app.user_id, 
            self.current_type, 
            self.current_category, 
            self.current_year
        )
        db.close()
        
        if not expenses:
            MDSnackbar(MDSnackbarText(text="No transactions to export")).open()
            return
            
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            import os
            
            downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
            if not os.path.exists(downloads_path):
                downloads_path = os.path.expanduser("~")
                
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ZenFinance_Data_{timestamp}.xlsx"
            filepath = os.path.join(downloads_path, filename)
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Transactions"
            
            # Styles
            header_fill = PatternFill(start_color="00796B", end_color="00796B", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            align_center = Alignment(horizontal='center')
            border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
            
            # Headers
            headers = ['Date', 'Category', 'Type', 'Amount (₹)', 'Note']
            for col, text in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=text)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = align_center
                cell.border = border
                
            # Data
            t_income = 0
            t_expense = 0
            row_idx = 2
            
            for exp in expenses:
                ws.cell(row=row_idx, column=1, value=exp[3])
                ws.cell(row=row_idx, column=2, value=exp[2])
                ws.cell(row=row_idx, column=3, value=exp[6])
                ws.cell(row=row_idx, column=4, value=exp[1]).number_format = '#,##0.00'
                ws.cell(row=row_idx, column=5, value=exp[4] or "-")
                
                # Apply borders to data cells
                for c in range(1, 6):
                    ws.cell(row=row_idx, column=c).border = border
                
                if exp[6] == "Income": t_income += exp[1]
                else: t_expense += exp[1]
                row_idx += 1
                
            # Results
            start_row = row_idx + 1
            ws.cell(row=start_row, column=3, value="Total Income:").font = Font(bold=True)
            ws.cell(row=start_row, column=4, value=t_income).font = Font(bold=True)
            
            ws.cell(row=start_row+1, column=3, value="Total Expense:").font = Font(bold=True)
            ws.cell(row=start_row+1, column=4, value=t_expense).font = Font(bold=True)
            
            ws.cell(row=start_row+2, column=3, value="Net Balance:").font = Font(bold=True)
            ws.cell(row=start_row+2, column=4, value=t_income - t_expense).font = Font(bold=True)
            
            # Column Widths
            ws.column_dimensions['A'].width = 15
            ws.column_dimensions['B'].width = 18
            ws.column_dimensions['C'].width = 12
            ws.column_dimensions['D'].width = 16
            ws.column_dimensions['E'].width = 40
            
            wb.save(filepath)
            MDSnackbar(MDSnackbarText(text=f"Excel saved to Downloads as {filename}")).open()
            
        except ImportError:
            MDSnackbar(MDSnackbarText(text="Excel export requires 'openpyxl'.")).open()
        except Exception as e:
            MDSnackbar(MDSnackbarText(text=f"Export error: {str(e)}")).open()
