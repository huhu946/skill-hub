@echo off
setlocal
cd /d "%~dp0"
set "PHOTO=%~1"
if not defined PHOTO set /p "PHOTO=Drag a photo here and press Enter: "
".venv\Scripts\python.exe" -B "scripts\generate.py" "%PHOTO:"=%"
if not errorlevel 1 start "" "%~dp0outputs"
pause
