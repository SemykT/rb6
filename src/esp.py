import cv2
import numpy as np
import math
import ctypes
from offsets import *

class ESP:
    def __init__(self, memory):
        self.mem = memory
        self.user32 = ctypes.windll.user32
        self.enabled = True
        self.show_boxes = True
        self.show_names = True
        self.show_hp = True
        self.show_distance = True
        self.show_weapons = True
        self.show_teammates = False
        self.max_distance = 100
        self.box_color = (0, 255, 0)
        self.name_color = (255, 255, 255)
        self.hp_color = (0, 255, 0)
        self.dist_color = (255, 255, 0)
        
    class RECT(ctypes.Structure):
        _fields_ = [
            ("left", ctypes.c_long),
            ("top", ctypes.c_long),
            ("right", ctypes.c_long),
            ("bottom", ctypes.c_long)
        ]
    
    def get_window_rect(self, hwnd):
        rect = self.RECT()
        self.user32.GetWindowRect(hwnd, ctypes.byref(rect))
        return (rect.left, rect.top,
                rect.right - rect.left,
                rect.bottom - rect.top)
    
    def get_players(self):
        players = []
        try:
            player_list = self.mem.read_int(PLAYER_BASE)
            count = self.mem.read_int(PLAYER_COUNT)
            
            if player_list and 0 < count < 100:
                for i in range(count):
                    player_ptr = self.mem.pm.read_int(
                        player_list + i * PLAYER_STRUCT_SIZE
                    )
                    if player_ptr:
                        name = self.mem.pm.read_string(player_ptr + PLAYER_NAME, 32)
                        x = self.mem.pm.read_float(player_ptr + PLAYER_POS_X)
                        y = self.mem.pm.read_float(player_ptr + PLAYER_POS_Y)
                        z = self.mem.pm.read_float(player_ptr + PLAYER_POS_Z)
                        health = self.mem.pm.read_int(player_ptr + PLAYER_HEALTH)
                        team = self.mem.pm.read_int(player_ptr + PLAYER_TEAM)
                        alive = self.mem.pm.read_int(player_ptr + PLAYER_IS_ALIVE)
                        weapon = self.mem.pm.read_int(player_ptr + PLAYER_WEAPON)
                        
                        dist = math.sqrt(x*x + y*y + z*z)
                        is_bot = team == 1 or "Bot" in name
                        
                        if alive and health > 0:
                            if not is_bot or self.show_teammates:
                                if dist < self.max_distance:
                                    players.append({
                                        'name': name, 'x': x, 'y': y, 'z': z,
                                        'health': health, 'distance': dist,
                                        'weapon': weapon
                                    })
            return players
        except:
            return []
    
    def world_to_screen(self, pos, matrix, w, h):
        try:
            x, y, z = pos
            sx = matrix[0]*x + matrix[4]*y + matrix[8]*z + matrix[12]
            sy = matrix[1]*x + matrix[5]*y + matrix[9]*z + matrix[13]
            sw = matrix[3]*x + matrix[7]*y + matrix[11]*z + matrix[15]
            
            if sw < 0.001:
                return None
            
            inv_w = 1.0 / sw
            sx *= inv_w
            sy *= inv_w
            
            return ((w/2) + (sx * w/2), (h/2) - (sy * h/2))
        except:
            return None
    
    def draw(self, frame, players, matrix, w, h):
        for p in players:
            screen = self.world_to_screen(
                (p['x'], p['y'], p['z']), matrix, w, h
            )
            
            if screen:
                sx, sy = int(screen[0]), int(screen[1])
                box_w = max(20, int(200 / p['distance'] * 10))
                box_h = max(40, int(400 / p['distance'] * 10))
                
                # Бокс
                if self.show_boxes:
                    color = self.box_color
                    if p['health'] <= 25:
                        color = (0, 0, 255)
                    elif p['health'] <= 50:
                        color = (0, 255, 255)
                    cv2.rectangle(frame, (sx-box_w//2, sy-box_h),
                                (sx+box_w//2, sy), color, 2)
                
                # Имя
                if self.show_names:
                    cv2.putText(frame, p['name'],
                              (sx-box_w//2, sy-box_h-10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                              self.name_color, 1)
                
                # HP бар
                if self.show_hp:
                    hp_pct = p['health'] / 100.0
                    cv2.rectangle(frame, (sx-box_w//2, sy-box_h-5),
                                (sx+box_w//2, sy-box_h-1), (0,0,255), 1)
                    cv2.rectangle(frame, (sx-box_w//2, sy-box_h-5),
                                (sx-box_w//2 + int(box_w*hp_pct), sy-box_h-1),
                                self.hp_color, -1)
                
                # Дистанция
                if self.show_distance:
                    cv2.putText(frame, f"{p['distance']:.1f}m",
                              (sx-box_w//2, sy+20),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                              self.dist_color, 1)
                
                # Оружие
                if self.show_weapons:
                    weapons = {1: "AK-47", 2: "M4A1", 3: "Pistol", 4: "Knife"}
                    weapon_name = weapons.get(p['weapon'], f"W{p['weapon']}")
                    cv2.putText(frame, weapon_name,
                              (sx-box_w//2, sy+35),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                              (255, 255, 255), 1)
