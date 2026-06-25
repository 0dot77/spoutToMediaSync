@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" set "PYTHON_EXE=python"

"%PYTHON_EXE%" spout_video_sender.py --config sender_left.json
echo.
echo Sender (LEFT) stopped. Press any key to close this window.
pause >nul
