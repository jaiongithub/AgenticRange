param(
    [switch]$WithFastModel
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Step($idx, $total, $msg) {
    Write-Progress -Activity "AgenticRange Setup" -Status $msg -PercentComplete ([int](($idx / $total) * 100))
    Write-Host "`n[$idx/$total] $msg" -ForegroundColor Cyan
}

function Invoke-Checked {
    param(
        [Parameter(Mandatory = $true)][scriptblock]$Command,
        [Parameter(Mandatory = $true)][string]$ErrorMessage
    )
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "$ErrorMessage (exit code $LASTEXITCODE)"
    }
}

Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  AgenticRange - Local Setup & Launcher (Windows)    " -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan

try {
    # 1. Check Python
    Step 1 6 "Checking Python 3.10+..."
    $pyCmd = $null
    if (Get-Command python -ErrorAction SilentlyContinue) {
        $pyCmd = "python"
    } elseif (Get-Command py -ErrorAction SilentlyContinue) {
        $pyCmd = "py"
    } else {
        throw "Python 3.10+ is not installed. Download it from https://www.python.org/downloads/ (check 'Add Python to PATH')."
    }
    Invoke-Checked { & $pyCmd --version } "Failed to run $pyCmd --version"

    # 2. Python venv + dependencies
    Step 2 6 "Setting up Python virtual environment & packages..."
    if (-not (Test-Path ".\venv\Scripts\python.exe")) {
        Write-Host "  Creating .\venv ..." -ForegroundColor Yellow
        Invoke-Checked { & $pyCmd -m venv venv } "Failed to create Python virtual environment"
    }
    Invoke-Checked { .\venv\Scripts\python.exe -m pip install --upgrade pip --quiet } "Failed to upgrade pip"
    Invoke-Checked { .\venv\Scripts\pip.exe install --progress-bar on -r requirements.txt } "Failed to install Python dependencies from requirements.txt"
    Write-Host "  [OK] Python dependencies ready." -ForegroundColor Green

    # 3. Frontend build (only if dist is missing)
    Step 3 6 "Checking frontend bundle (frontend/dist)..."
    if (-not (Test-Path ".\frontend\dist\index.html")) {
        if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
            throw "Node.js / npm is required to build the frontend. Install LTS from https://nodejs.org/"
        }
        Write-Host "  Building React UI (npm install + npm run build)..." -ForegroundColor Yellow
        Push-Location .\frontend
        try {
            Invoke-Checked { npm install } "npm install failed in frontend/"
            Invoke-Checked { npm run build } "npm run build failed in frontend/"
        } finally {
            Pop-Location
        }
    }
    Write-Host "  [OK] Frontend bundle ready." -ForegroundColor Green

    # 4. Check / auto-install Ollama
    Step 4 6 "Checking Ollama installation..."
    if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
        Write-Host "  Ollama not found. Installing Ollama..." -ForegroundColor Yellow
        if (Get-Command winget -ErrorAction SilentlyContinue) {
            Invoke-Checked { winget install -e --id Ollama.Ollama --accept-package-agreements --accept-source-agreements } "winget failed to install Ollama"
        } else {
            $installer = Join-Path $env:TEMP "OllamaSetup.exe"
            Write-Host "  Downloading OllamaSetup.exe from https://ollama.com/download/OllamaSetup.exe ..." -ForegroundColor Yellow
            Invoke-WebRequest -Uri "https://ollama.com/download/OllamaSetup.exe" -OutFile $installer
            $proc = Start-Process -FilePath $installer -ArgumentList "/VERYSILENT" -Wait -PassThru
            if ($proc.ExitCode -ne 0) {
                throw "Ollama installer exited with code $($proc.ExitCode)"
            }
        }
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
        if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
            $defaultOllama = Join-Path $env:LOCALAPPDATA "Programs\Ollama"
            if (Test-Path (Join-Path $defaultOllama "ollama.exe")) {
                $env:Path += ";$defaultOllama"
            } else {
                throw "Ollama installed but not on PATH yet. Close and reopen PowerShell, then re-run .\start.ps1."
            }
        }
    }
    Write-Host "  [OK] Ollama CLI found." -ForegroundColor Green

    # 5. Start Ollama & pull required model(s)
    Step 5 6 "Starting Ollama service & checking models..."
    $ollamaReady = $false
    try {
        Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2 | Out-Null
        $ollamaReady = $true
    } catch {
        Write-Host "  Starting 'ollama serve' in background..." -ForegroundColor Yellow
        Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
        for ($i = 0; $i -lt 30; $i++) {
            Start-Sleep -Seconds 1
            try {
                Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2 | Out-Null
                $ollamaReady = $true
                break
            } catch {}
        }
    }
    if (-not $ollamaReady) {
        throw "Ollama did not respond on http://127.0.0.1:11434. Try running 'ollama serve' manually in another terminal."
    }

    $tagsResp = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
    $tags = @($tagsResp.models | ForEach-Object { $_.name })
    $defaultModel = if ($env:AGENTICRANGE_MODEL) { $env:AGENTICRANGE_MODEL } else { "qwen3.5:4b" }
    if ($tags -notcontains $defaultModel) {
        Write-Host "  Pulling $defaultModel (this may take a few minutes on first run)..." -ForegroundColor Yellow
        Invoke-Checked { ollama pull $defaultModel } "Failed to pull model $defaultModel"
    }
    if ($WithFastModel -and ($tags -notcontains "qwen3.5:2b")) {
        Write-Host "  Pulling qwen3.5:2b (fast CPU option)..." -ForegroundColor Yellow
        Invoke-Checked { ollama pull qwen3.5:2b } "Failed to pull model qwen3.5:2b"
    }
    Write-Host "  [OK] Ollama & model ($defaultModel) ready." -ForegroundColor Green

    # 6. Check port 8000 & launch AgenticRange
    Step 6 6 "Launching AgenticRange at http://127.0.0.1:8000 ..."
    $portBusy = $false
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $tcp.Connect("127.0.0.1", 8000)
        $tcp.Close()
        $portBusy = $true
    } catch {}
    if ($portBusy) {
        throw "Port 8000 is already in use. Stop the other process (or open http://127.0.0.1:8000 if AgenticRange is already running)."
    }

    Write-Progress -Activity "AgenticRange Setup" -Completed
    Write-Host "`nOpen http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop.`n" -ForegroundColor Green
    Invoke-Checked { .\venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000 } "AgenticRange server exited with an error"
} catch {
    Write-Progress -Activity "AgenticRange Setup" -Completed
    Write-Host "`n[ERROR] $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
