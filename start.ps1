$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== AgenticRange (Native Windows, CPU-First) ===" -ForegroundColor Cyan

# 1. Check venv
if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    .\venv\Scripts\pip.exe install -r requirements.txt
}

# 2. Build frontend if dist does not exist
if (-not (Test-Path ".\frontend\dist\index.html")) {
    Write-Host "Building frontend..." -ForegroundColor Yellow
    Push-Location .\frontend
    npm install
    npm run build
    Pop-Location
}

# 3. Check Ollama
try {
    Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2 | Out-Null
    Write-Host "[OK] Ollama is running." -ForegroundColor Green
} catch {
    Write-Host "Starting Ollama in background..." -ForegroundColor Yellow
    Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
}

Write-Host "Starting AgenticRange at http://127.0.0.1:8000 ..." -ForegroundColor Cyan
.\venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000
