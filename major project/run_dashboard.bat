@echo off
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo.
echo Starting dashboard...
echo Dashboard will open at: http://localhost:8050
echo Press Ctrl+C to stop the server
echo.
python src\dashboard_dash.py
