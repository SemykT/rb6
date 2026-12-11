@echo off
setlocal
cd /d "%~dp0"
title RobRun ESP Builder
py -3.10 -m pip install --upgrade pip
if errorlevel 1 goto error
py -3.10 -m pip install -r requirements.txt
if errorlevel 1 goto error
py -3.10 -m PyInstaller --noconfirm --clean --onefile --windowed --name RobRun-ESP --paths src --collect-all PySide6 src\main.py
if errorlevel 1 goto error
if not exist dist\RobRun-ESP.exe goto error
echo Build OK: dist\RobRun-ESP.exe
pause
exit /b 0
:error
echo BUILD FAILED. See the error above.
pause
exit /b 1
