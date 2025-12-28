# Database Management Utility Launcher
# Activates virtual environment and runs database manager

Write-Host "========================================"
Write-Host "Database Management Utility"
Write-Host "========================================"
Write-Host ""

# Change to project root directory
Set-Location $PSScriptRoot

# Check if virtual environment exists
if (-Not (Test-Path ".venv\Scripts\Activate.ps1")) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup first."
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
& ".venv\Scripts\Activate.ps1"

# Run database manager
Write-Host ""
Write-Host "Starting database manager..."
Write-Host ""
python scripts\manage_database.py

# Deactivate virtual environment
deactivate

Write-Host ""
Read-Host "Press Enter to exit"
