from __future__ import annotations

import ctypes
import sys
import time
from ctypes import wintypes

from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QApplication, QWidget

from memory import Memory, MemoryErrorBase
from esp import ESP
from menu import OverlayMenu
from offsets import PROCESS_NAME, GAME_BUILD

user32 = ctypes.windll.user32


class RECT(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                ("right", wintypes.LONG), ("bottom", wintypes.LONG)]


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


def find_game_window(pid: int):
    found = []
    enum_cb_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    @enum_cb_type
    def callback(hwnd, _):
        window_pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(window_pid))
        if window_pid.value == pid and user32.IsWindowVisible(hwnd) and user32.GetWindow(hwnd, 4) == 0:
            if user32.GetWindowTextLengthW(hwnd) > 0:
                found.append(hwnd)
        return True

    user32.EnumWindows(callback, 0)
    return found[0] if found else None


def client_screen_rect(hwnd):
    rect = RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
        return None
    origin = POINT(0, 0)
    if not user32.ClientToScreen(hwnd, ctypes.byref(origin)):
        return None
    width, height = rect.right - rect.left, rect.bottom - rect.top
    if width <= 0 or height <= 0:
        return None
    return origin.x, origin.y, width, height


class ESPOverlay(QWidget):
    def __init__(self, memory, hwnd):
        super().__init__()
        self.memory = memory
        self.hwnd = hwnd
        self.esp = ESP(memory)
        self.menu = OverlayMenu(self.esp)
        self.players = []
        self.status = "Подключено. Проверка данных..."
        self.setWindowTitle("RobRun ESP")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setFocusPolicy(Qt.NoFocus)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)
        self.last_poll = 0.0

    def tick(self):
        if not user32.IsWindow(self.hwnd):
            self.status = "Окно игры закрыто"
            self.hide()
            self.timer.stop()
            return
        rect = client_screen_rect(self.hwnd)
        if rect:
            x, y, w, h = rect
            self.setGeometry(x, y, w, h)
            if not self.isVisible():
                self.show()
        now = time.monotonic()
        if now - self.last_poll >= 0.05:
            self.players = self.esp.projected_players(max(1, self.width()), max(1, self.height()))
            self.status = self.esp.last_error or f"Игроков: {len(self.players)}"
            self.last_poll = now
        self.update()

        # Global hotkeys; no hooks or anti-cheat manipulation.
        for vk, qt_key in ((0x4D, Qt.Key_M), (0x57, Qt.Key_W),
                           (0x53, Qt.Key_S), (0x45, Qt.Key_E),
                           (0x51, Qt.Key_Q), (0x26, Qt.Key_Up),
                           (0x28, Qt.Key_Down)):
            if user32.GetAsyncKeyState(vk) & 1:
                if qt_key == Qt.Key_Q:
                    QApplication.quit()
                    return
                self.menu.handle_key(qt_key)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        if self.esp.enabled:
            for player in self.players:
                x, y = int(player["screen_x"]), int(player["screen_y"])
                color = QColor(*self.esp.box_color)
                painter.setPen(QPen(color, 2))
                if self.esp.show_boxes:
                    painter.drawRect(x - 9, y - 18, 18, 36)
                if self.esp.show_names:
                    painter.setPen(QColor(*self.esp.name_color))
                    painter.setFont(QFont("Segoe UI", 9))
                    painter.drawText(x - 80, y - 24, 160, 16, Qt.AlignCenter, player["name"])
                if self.esp.show_hp:
                    hp = max(0, min(100, player["health"]))
                    painter.setPen(QPen(QColor(20, 20, 20), 1))
                    painter.setBrush(QColor(35, 35, 35, 220))
                    painter.drawRect(x - 10, y + 21, 20, 4)
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(QColor(*self.esp.hp_color))
                    painter.drawRect(x - 10, y + 21, int(20 * hp / 100), 4)
                if self.esp.show_weapons:
                    painter.setPen(QColor(245, 245, 245))
                    painter.setFont(QFont("Segoe UI", 8))
                    painter.drawText(x - 60, y + 40, 120, 14, Qt.AlignCenter,
                                     f"Weapon {player['weapon']}")
        self.menu.draw(painter)
        painter.setPen(QColor(255, 210, 80))
        painter.setFont(QFont("Segoe UI", 8))
        painter.drawText(12, self.height() - 12, self.status[:150])
        painter.end()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("RobRun ESP")
    memory = Memory(PROCESS_NAME)
    try:
        memory.connect()
    except MemoryErrorBase as exc:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.critical(None, "RobRun ESP — ошибка", str(exc) +
            "\n\nЗапустите RobRun и повторите запуск ESP.")
        return 2

    hwnd = find_game_window(memory.pm.process_id)
    if not hwnd:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.critical(None, "RobRun ESP — окно не найдено",
            "Процесс найден, но видимое окно игры не обнаружено.\n"
            "Переключите игру в оконный или безрамочный режим.")
        memory.close()
        return 3

    overlay = ESPOverlay(memory, hwnd)
    overlay.show()
    result = app.exec()
    memory.close()
    return result


if __name__ == "__main__":
    raise SystemExit(main())
