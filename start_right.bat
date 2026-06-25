@echo off
setlocal
set "APP_DIR=%~dp0"
set "VIDEO_DIR=%APP_DIR%videos\right"
set "CONFIG=sender_right.json"

cd /d "%APP_DIR%"

set "HAS_MEDIA="
for %%E in (mp4 mov webm mkv avi m4v wmv jpg jpeg png bmp tif tiff webp) do (
    if exist "%VIDEO_DIR%\*.%%E" set "HAS_MEDIA=1"
)

if not defined HAS_MEDIA (
    echo No video or image file found in:
    echo %VIDEO_DIR%
    echo.
    echo Put one video or image file in that folder first.
    echo.
    pause
    exit /b 1
)

start "Spout Sender RIGHT" /min /D "%APP_DIR%" "%ComSpec%" /D /K ""%APP_DIR%run_sender_right.bat""

timeout /t 4 /nobreak >nul

call :resolve_mediasync
if not exist "%MEDIASYNC_EXE%" (
    echo MediaSyncM2.exe was not found:
    echo %MEDIASYNC_EXE%
    echo.
    echo If MediaSync is installed somewhere else, create:
    echo %APP_DIR%mediasync_path.txt
    echo.
    echo Put the full MediaSyncM2 folder path in that file, for example:
    echo D:\MediaSync_11_14_21_Player\MediaSyncM2
    echo.
    pause
    exit /b 1
)

start "MediaSyncM2" /D "%MEDIASYNC_DIR%" "%MEDIASYNC_EXE%"
exit /b 0

:resolve_mediasync
set "MEDIASYNC_DIR="
if exist "%APP_DIR%mediasync_path.txt" (
    set /p MEDIASYNC_DIR=<"%APP_DIR%mediasync_path.txt"
)
if defined MEDIASYNC_DIR (
    set "MEDIASYNC_EXE=%MEDIASYNC_DIR%\MediaSyncM2.exe"
    if exist "%MEDIASYNC_EXE%" exit /b 0
)
for %%D in (
    "%APP_DIR%MediaSyncM2"
    "%APP_DIR%..\MediaSyncM2"
    "%APP_DIR%MediaSync_11_14_21_Player\MediaSyncM2"
    "%APP_DIR%..\MediaSync_11_14_21_Player\MediaSyncM2"
    "%APP_DIR%MediaSync_11_14_21_Player\MediaSync_11_14_21_Player\MediaSyncM2"
    "%APP_DIR%..\MediaSync_11_14_21_Player\MediaSync_11_14_21_Player\MediaSyncM2"
    "C:\MediaSync_11_14_21_Player\MediaSyncM2"
    "C:\MediaSync_11_14_21_Player\MediaSync_11_14_21_Player\MediaSyncM2"
    "%USERPROFILE%\Desktop\MediaSync_11_14_21_Player\MediaSyncM2"
    "%USERPROFILE%\Desktop\MediaSync_11_14_21_Player\MediaSync_11_14_21_Player\MediaSyncM2"
    "%USERPROFILE%\OneDrive\Desktop\MediaSync_11_14_21_Player\MediaSyncM2"
    "%USERPROFILE%\OneDrive\Desktop\MediaSync_11_14_21_Player\MediaSync_11_14_21_Player\MediaSyncM2"
) do (
    if exist "%%~D\MediaSyncM2.exe" (
        set "MEDIASYNC_DIR=%%~D"
        set "MEDIASYNC_EXE=%%~D\MediaSyncM2.exe"
        exit /b 0
    )
)
set "MEDIASYNC_DIR=C:\MediaSync_11_14_21_Player\MediaSyncM2"
set "MEDIASYNC_EXE=%MEDIASYNC_DIR%\MediaSyncM2.exe"
exit /b 0
