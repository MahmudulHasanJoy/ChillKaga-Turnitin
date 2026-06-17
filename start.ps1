# ChillKaga — ONE command: frontend + backend on http://localhost:3000

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
Set-Location $Root

Write-Host "Building ChillKaga web UI..." -ForegroundColor Yellow
Set-Location "$Root\web"
if (-not (Test-Path node_modules)) {
    npm install
}
npm run build
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Set-Location $Root
Write-Host ""
Write-Host "Starting ChillKaga (API + web) on http://localhost:3000" -ForegroundColor Cyan
Write-Host "API docs: http://localhost:3000/docs" -ForegroundColor Gray
Write-Host ""

& "$Root\venv\Scripts\python.exe" -m uvicorn server:app --host 0.0.0.0 --port 3000 --reload
