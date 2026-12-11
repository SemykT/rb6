@echo off
title RobRun ESP Builder
color 0a
echo ====================================
echo    RobRun ESP - Сборка
echo ====================================
echo.

echo [1/3] Установка зависимостей...
pip install -r requirements.txt

echo.
echo [2/3] Сборка EXE...
pyinstaller --onefile --noconsole --name "RobRun-ESP" ^
  --add-data "src;src" ^
  --hidden-import pymem ^
  --hidden-import cv2 ^
  --hidden-import numpy ^
  --hidden-import win32api ^
  --hidden-import win32con ^
  --hidden-import win32process ^
  --hidden-import win32security ^
  src/main.py

echo.
echo [3/3] Готово!
echo.
echo Файл: dist\RobRun-ESP.exe
echo.
pause
