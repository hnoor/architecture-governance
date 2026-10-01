$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Error "Virtual environment not found at .venv. Create it first with: python -m venv .venv"
    exit 1
}

Write-Host "Starting Architecture Governance API..."
Write-Host "API:     http://127.0.0.1:8000"
Write-Host "Swagger: http://127.0.0.1:8000/docs"
Write-Host ""

& $VenvPython `
    -m uvicorn `
    app.main:app `
    --app-dir backend `
    --reload `
    --host 127.0.0.1 `
    --port 8000