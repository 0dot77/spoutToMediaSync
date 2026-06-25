@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" set "PYTHON_EXE=python"

"%PYTHON_EXE%" spout_video_sender.py --config sender_right.json
echo.
echo Sender (RIGHT) stopped. Press any key to close this window.
pause >nul
