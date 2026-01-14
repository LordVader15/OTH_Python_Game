rem Copyright (c) 2025 Marlon Fehr
@echo off
setlocal
title OTH Python Game Launcher

rem Ensure we run from this script's directory
cd /d "%~dp0"

rem Check for Python 3.14 availability via the Windows Python launcher
py -3.14 -V >nul 2>&1
if errorlevel 1 goto missingPython

echo Launching the OTH console game with Python 3.14...
py -3.14 spiel.py

rem Keep the window open after execution
pause
goto :eof

:missingPython
echo Python 3.14 is not available. Please install it or register it with the Python launcher.
set /p installChoice=Would you like to open the Python download page? (y/n): 
if /i "%installChoice%"=="y" (
    start "" "https://www.python.org/downloads/"
    echo Download the latest 3.14 installer, run it, and ensure the "Add python.exe to PATH" option is selected.
)

exit /b 1
