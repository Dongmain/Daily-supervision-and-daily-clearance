$ErrorActionPreference = "Stop"

$backendDir = Resolve-Path (Join-Path $PSScriptRoot "..\..\backend")
Set-Location $backendDir

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "[backend] Creating virtual environment..."
    try {
        py -3 -m venv .venv
    }
    catch {
        python -m venv .venv
    }
}

if (-not (Test-Path ".venv\Scripts\uvicorn.exe")) {
    Write-Host "[backend] Installing Python dependencies..."
    & ".venv\Scripts\python.exe" -m pip install --upgrade pip
    & ".venv\Scripts\python.exe" -m pip install -r requirements.txt
}
else {
    Write-Host "[backend] Python dependencies already available. Skipping install."
}

Write-Host "[backend] Starting FastAPI server on http://localhost:8000"
& ".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
