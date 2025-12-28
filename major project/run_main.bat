@echo off
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo.
echo Running main pipeline...
python src\main.py
echo.
pause
