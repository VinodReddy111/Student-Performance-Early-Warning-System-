# Activate virtual environment and run main pipeline
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& "$PSScriptRoot\.venv\Scripts\Activate.ps1"
Write-Host ""
Write-Host "Running main pipeline..." -ForegroundColor Green
python "$PSScriptRoot\src\main.py"
Write-Host ""
Read-Host "Press Enter to exit"
