import cv2
import numpy as np
import time
import ctypes
import os
import sys

from memory import Memory
from esp import ESP
from menu import Menu
from bypass import Bypass
from offsets import *

class RobRunESP:
    def __init__(self):
        self.memory = Memory("RobRun.exe")
        self.esp = None
        self.menu = None
        self.bypass = Bypass()
        self.running = True
        
    def initialize(self):
        print("=" * 50)
        print("  ROBRUN ESP v2.0")
        print("  by GitHub Actions")
        print("=" * 50)
        
        # Обход защиты
        print("[*] Обход защиты...")
        self.bypass.bypass_eac()
        self.bypass.hide_from_task_manager()
        self.bypass.randomize_process_name()
        
        # Подключение к игре
        print("[*] Подключение к игре...")
        if not self.memory.connect():
            print("[-] Ошибка: не удалось подключиться к процессу RobRun.exe.")
            print("[*] Проверьте, что приложение запущено, затем перезапустите программу.")
            sys.exit(1)
        
        print(f"[+] Base address: {hex(self.memory.base)}")
        
        # Инициализация
        self.esp = ESP(self.memory)
        self.menu = Menu(self.esp)
        
        # Окно
        cv2.namedWindow("RobRun ESP", cv2.WINDOW_NORMAL)
        cv2.setWindowProperty("RobRun ESP", cv2.WND_PROP_TOPMOST, 1)
        
        print("[+] ESP запущен!")
        print("[*] Управление:")
        print("    M - Меню")
        print("    W/S - Навигация")
        print("    E/Enter - Выбрать")
        print("    Q - Выход")
        print("=" * 50)
    
    def run(self):
        self.initialize()
        
        hwnd = ctypes.windll.user32.FindWindowW(None, "RobRun")
        if not hwnd:
            print("[-] Окно игры не найдено!")
            return
        
        while self.running:
            try:
                # Получаем размеры окна
                rect = self.esp.RECT()
                ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
                w = rect.right - rect.left
                h = rect.bottom - rect.top
                
                if w > 0 and h > 0:
                    # Создаем кадр
                    frame = np.zeros((h, w, 3), dtype=np.uint8)
                    
                    # Получаем данные
                    matrix = self.memory.read_matrix(CAMERA_MATRIX)
                    players = self.esp.get_players()
                    
                    # Рисуем ESP
                    if self.esp.enabled:
                        self.esp.draw(frame, players, matrix, w, h)
                    
                    # Рисуем меню
                    self.menu.draw_menu(frame)
                    
                    # Показываем
                    cv2.imshow("RobRun ESP", frame)
                    
                    # Обработка ввода
                    self.menu.handle_input()
                    
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q') or key == ord('Q'):
                        self.running = False
                        break
                
                time.sleep(0.01)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[!] Ошибка: {e}")
                time.sleep(1)
        
        cv2.destroyAllWindows()
        print("[*] ESP остановлен")

if __name__ == "__main__":
    esp = RobRunESP()
    esp.run()
