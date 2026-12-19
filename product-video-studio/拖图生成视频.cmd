@echo off
setlocal
cd /d "%~dp0"
set "PHOTO=%~1"
if not defined PHOTO set /p "PHOTO=Drag a photo here and press Enter: "
if not exist ".venv\Scripts\python.exe" (
    echo Set up the local Python environment using SETUP.md first.
    pause
    exit /b 1
)
set "LTX_READY=1"
if not exist ".ltx\Scripts\python.exe" set "LTX_READY="
if not exist "engine\main.py" set "LTX_READY="
if not exist "engine\models\checkpoints\ltxv-2b-0.9.8-distilled-fp8.safetensors" set "LTX_READY="
if not exist "engine\models\text_encoders\t5xxl_fp8_e4m3fn.safetensors" set "LTX_READY="
if defined LTX_READY (
    ".venv\Scripts\python.exe" -X utf8 -B "scripts\ltx.py" "%PHOTO:"=%" --prompt "Locked camera. A gentle change of light reveals the surface texture. Keep the product shape, color and printed details stable."
) else (
    ".venv\Scripts\python.exe" -X utf8 -B "scripts\generate.py" "%PHOTO:"=%"
)
if not errorlevel 1 start "" "%~dp0outputs"
pause
