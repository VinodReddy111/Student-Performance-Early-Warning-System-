# Activate virtual environment and run dashboard
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& "$PSScriptRoot\.venv\Scripts\Activate.ps1"
Write-Host ""
Write-Host "Starting dashboard..." -ForegroundColor Green
Write-Host "Dashboard will open at: http://localhost:8050" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Open browser after 3 seconds
Start-Job -ScriptBlock {
    Start-Sleep -Seconds 3
    Start-Process "http://localhost:8050"
} | Out-Null

python "$PSScriptRoot\src\dashboard_dash.py"
