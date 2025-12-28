@echo off
REM Database Management Utility Launcher
REM Activates virtual environment and runs database manager

echo ========================================
echo Database Management Utility
echo ========================================
echo.

REM Change to project root directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please run setup first.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Run database manager
echo.
echo Starting database manager...
echo.
python scripts\manage_database.py

REM Deactivate virtual environment
deactivate

echo.
pause
