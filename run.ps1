Set-Location $PSScriptRoot

Write-Host "=======================================================" -ForegroundColor Cyan
Write-Host " Starting LLM Based Intelligent Tutoring System..." -ForegroundColor Green
Write-Host "=======================================================" -ForegroundColor Cyan

if (Test-Path ".\venv\Scripts\python.exe") {
    & ".\venv\Scripts\python.exe" run.py
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    py run.py
} else {
    python run.py
}
