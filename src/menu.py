import cv2
import numpy as np
import ctypes

class Menu:
    def __init__(self, esp):
        self.esp = esp
        self.user32 = ctypes.windll.user32
        self.visible = True
        self.selected = 0
        self.items = [
            ("ESP Включен", lambda: setattr(self.esp, 'enabled', not self.esp.enabled)),
            ("Боксы", lambda: setattr(self.esp, 'show_boxes', not self.esp.show_boxes)),
            ("Имена", lambda: setattr(self.esp, 'show_names', not self.esp.show_names)),
            ("HP Бары", lambda: setattr(self.esp, 'show_hp', not self.esp.show_hp)),
            ("Дистанция", lambda: setattr(self.esp, 'show_distance', not self.esp.show_distance)),
            ("Оружие", lambda: setattr(self.esp, 'show_weapons', not self.esp.show_weapons)),
            ("Показывать тиммейтов", lambda: setattr(self.esp, 'show_teammates', not self.esp.show_teammates)),
            ("Дистанция: 100m", self.change_distance),
            ("Цвет бокса", self.change_box_color),
        ]
    
    def change_distance(self):
        distances = [50, 100, 150, 200, 300, 500]
        current = distances.index(self.esp.max_distance) if self.esp.max_distance in distances else 1
        self.esp.max_distance = distances[(current + 1) % len(distances)]
    
    def change_box_color(self):
        colors = [(0, 255, 0), (255, 0, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255)]
        current = colors.index(self.esp.box_color) if self.esp.box_color in colors else 0
        self.esp.box_color = colors[(current + 1) % len(colors)]
    
    def draw_menu(self, frame):
        if not self.visible:
            return
        
        h, w = frame.shape[:2]
        menu_w = 300
        menu_h = len(self.items) * 35 + 50
        x = 20
        y = 20
        
        # Фон меню
        overlay = frame.copy()
        cv2.rectangle(overlay, (x, y), (x + menu_w, y + menu_h), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
        
        # Заголовок
        cv2.putText(frame, "ROBRUN ESP v2.0", (x + 10, y + 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Пункты меню
        for i, (name, _) in enumerate(self.items):
            item_y = y + 55 + i * 35
            
            if i == self.selected:
                cv2.rectangle(frame, (x + 5, item_y - 20),
                            (x + menu_w - 5, item_y + 10), (100, 100, 255), -1)
            
            # Значение
            value = self.get_item_value(i)
            
            if value is not None:
                cv2.putText(frame, f"{name}: {value}", (x + 15, item_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            else:
                cv2.putText(frame, name, (x + 15, item_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    def get_item_value(self, index):
        if index == 0: return "ON" if self.esp.enabled else "OFF"
        if index == 1: return "ON" if self.esp.show_boxes else "OFF"
        if index == 2: return "ON" if self.esp.show_names else "OFF"
        if index == 3: return "ON" if self.esp.show_hp else "OFF"
        if index == 4: return "ON" if self.esp.show_distance else "OFF"
        if index == 5: return "ON" if self.esp.show_weapons else "OFF"
        if index == 6: return "ON" if self.esp.show_teammates else "OFF"
        if index == 7: return f"{self.esp.max_distance}m"
        if index == 8: return str(self.esp.box_color)
        return None
    
    def handle_input(self):
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('m') or key == ord('M'):
            self.visible = not self.visible
        
        if not self.visible:
            return
        
        if key == ord('w') or key == ord('W'):
            self.selected = (self.selected - 1) % len(self.items)
        elif key == ord('s') or key == ord('S'):
            self.selected = (self.selected + 1) % len(self.items)
        elif key == ord('e') or key == ord('E') or key == 13:  # Enter
            self.items[self.selected][1]()
