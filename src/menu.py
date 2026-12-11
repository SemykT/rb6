from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen


class OverlayMenu:
    def __init__(self, esp):
        self.esp = esp
        self.visible = True
        self.selected = 0
        self.items = [
            ("ESP", lambda: self._toggle("enabled")),
            ("Боксы / маркеры", lambda: self._toggle("show_boxes")),
            ("Имена", lambda: self._toggle("show_names")),
            ("HP", lambda: self._toggle("show_hp")),
            ("Дистанция (нет offset игрока)", lambda: None),
            ("Оружие", lambda: self._toggle("show_weapons")),
            ("Цвет маркера", self.change_color),
        ]

    def _toggle(self, name):
        setattr(self.esp, name, not getattr(self.esp, name))

    def change_color(self):
        colors = [(30, 230, 80), (255, 180, 30), (80, 150, 255), (230, 70, 180)]
        try:
            idx = colors.index(self.esp.box_color)
        except ValueError:
            idx = 0
        self.esp.box_color = colors[(idx + 1) % len(colors)]

    def handle_key(self, key):
        if key == Qt.Key_M:
            self.visible = not self.visible
        elif not self.visible:
            return
        elif key in (Qt.Key_W, Qt.Key_Up):
            self.selected = (self.selected - 1) % len(self.items)
        elif key in (Qt.Key_S, Qt.Key_Down):
            self.selected = (self.selected + 1) % len(self.items)
        elif key in (Qt.Key_E, Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.items[self.selected][1]()

    def draw(self, painter: QPainter):
        if not self.visible:
            return
        x, y, width = 18, 18, 330
        height = 54 + len(self.items) * 31
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(18, 20, 25, 220))
        painter.drawRoundedRect(x, y, width, height, 8, 8)
        painter.setPen(QColor(60, 220, 255))
        painter.setFont(QFont("Segoe UI", 11, QFont.Bold))
        painter.drawText(x + 12, y + 25, "ROBRUN ESP — M: меню")
        painter.setFont(QFont("Segoe UI", 9))
        for i, (label, _) in enumerate(self.items):
            yy = y + 52 + i * 31
            if i == self.selected:
                painter.setBrush(QColor(70, 100, 150, 190))
                painter.drawRoundedRect(x + 7, yy - 19, width - 14, 26, 4, 4)
            attr = ["enabled", "show_boxes", "show_names", "show_hp", None, "show_weapons", None][i]
            if attr:
                value = "ON" if getattr(self.esp, attr) else "OFF"
            elif i == 4:
                value = "OFF"
            else:
                value = str(self.esp.box_color)
            painter.setPen(QColor(245, 245, 245))
            painter.drawText(x + 14, yy, f"{label}: {value}")
