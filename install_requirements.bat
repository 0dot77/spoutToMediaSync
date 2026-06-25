@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"

set "HAS_UV="
where uv >nul 2>nul
if %ERRORLEVEL% EQU 0 set "HAS_UV=1"

if exist "%PYTHON_EXE%" (
  if defined HAS_UV (
    uv pip install --python "%PYTHON_EXE%" -r requirements.txt
  ) else (
    "%PYTHON_EXE%" -m pip install -r requirements.txt
  )
  goto :done
)

if defined HAS_UV (
  uv venv --python 3.12 "%~dp0.venv"
  uv pip install --python "%PYTHON_EXE%" -r requirements.txt
  goto :done
)

python -m pip install -r requirements.txt

:done
echo.
echo Done. Press any key to close this window.
pause >nul
