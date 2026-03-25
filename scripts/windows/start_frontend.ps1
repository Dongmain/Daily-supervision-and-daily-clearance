$ErrorActionPreference = "Stop"

$frontendDir = Resolve-Path (Join-Path $PSScriptRoot "..\..\frontend")
Set-Location $frontendDir

if (-not (Test-Path "node_modules")) {
    Write-Host "[frontend] Installing Node dependencies..."
    npm install
}
else {
    Write-Host "[frontend] Node dependencies already available. Skipping install."
}

Write-Host "[frontend] Starting Vite dev server on http://localhost:5173"
npm run dev -- --host 0.0.0.0 --port 5173
