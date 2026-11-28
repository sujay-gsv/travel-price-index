# One-time setup: Python environment, frontend packages, env file.
# Run from the project root:  powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent

Write-Host "Creating backend virtual environment..."
python -m venv "$root\backend\.venv"
& "$root\backend\.venv\Scripts\python.exe" -m pip install -q -r "$root\backend\requirements.txt" pytest ruff bandit pip-audit

Write-Host "Installing frontend packages..."
Push-Location "$root\frontend"
npm ci --no-fund
Pop-Location

if (-not (Test-Path "$root\backend\.env")) {
    "DATABASE_URL=`nCORS_ORIGINS=http://localhost:5173" | Out-File -Encoding utf8 "$root\backend\.env"
    Write-Host "Created backend\.env - put your Neon DATABASE_URL in it, then run: scripts\init-db.ps1"
}
Write-Host "Setup done."
