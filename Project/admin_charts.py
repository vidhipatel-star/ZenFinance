from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.properties import ObjectProperty, ListProperty

class AdminBarChart(Widget):
    data = ObjectProperty([]) # List of tuples: [(label, value), ...]
    bar_color = ListProperty([0.2, 0.6, 0.8, 1])
    
    def update_chart(self):
        self.canvas.clear()
        if not self.data:
            return
            
        values = [x[1] for x in self.data]
        max_val = max(values) if values else 0
        if max_val == 0:
             max_val = 1
        
        # Dimensions
        x_start = self.x + 40
        y_start = self.y + 30
        width = self.width - 20
        height = self.height - 20
        
        bar_width = (width - x_start) / len(self.data) * 0.6
        spacing = (width - x_start) / len(self.data)
        
        with self.canvas:
            # Axis
            Color(0.5, 0.5, 0.5, 1)
            Line(points=[x_start, y_start, width, y_start], width=1.2) # X
            Line(points=[x_start, y_start, x_start, height], width=1.2) # Y
            
            # Bars
            Color(*self.bar_color)
            for i, (label, val) in enumerate(self.data):
                bar_height = (val / max_val) * (height - y_start - 20)
                pos_x = x_start + (i * spacing) + 10
                
                Rectangle(pos=(pos_x, y_start), size=(bar_width, bar_height))

class AdminPieChart(Widget):
    data = ObjectProperty({}) # {Label: Value}
    
    def update_chart(self):
        self.canvas.clear()
        if not self.data:
            return
        
        total = sum(self.data.values())
        if total == 0: return

        angle_start = 0
        center_x = self.center_x
        center_y = self.center_y
        radius = min(self.width, self.height) / 2.2

        colors = [
            (0.2, 0.6, 0.6, 1), # Teal
            (1.0, 0.8, 0.4, 1), # Orange
            (0.8, 0.3, 0.3, 1), # Red
            (0.4, 0.4, 0.8, 1), # Blue
            (0.6, 0.3, 0.6, 1), # Purple
            (0.5, 0.8, 0.2, 1)  # Green
        ]

        with self.canvas:
            for i, (cat, val) in enumerate(self.data.items()):
                angle_end = angle_start + (360 * (val / total))
                Color(*colors[i % len(colors)])
                Ellipse(
                    pos=(center_x - radius, center_y - radius),
                    size=(radius*2, radius*2),
                    angle_start=angle_start,
                    angle_end=angle_end
                )
                angle_start = angle_end
