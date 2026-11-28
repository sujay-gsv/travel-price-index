# Every quality and security check the project uses. Exits non-zero on the first failure.
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$py = "$root\backend\.venv\Scripts\python.exe"

function Step($name, [scriptblock]$cmd) {
    Write-Host "== $name"
    & $cmd
    if ($LASTEXITCODE -ne 0) { throw "$name failed" }
}

Push-Location "$root\backend"
Step "ruff (lint + security rules)" { & $py -m ruff check app ..\tests }
Step "ruff format" { & $py -m ruff format --check app ..\tests }
Step "bandit (security)" { & $py -m bandit -q -r app -c pyproject.toml }
Step "pip-audit (dependencies)" { & $py -m pip_audit -r requirements.txt }
Step "pytest" { & $py -m pytest -q }
Pop-Location

Push-Location "$root\frontend"
Step "eslint" { npm run lint }
Step "prettier" { npx prettier --check src }
Step "npm audit" { npm audit --audit-level=high }
Step "build" { npm run build }
Pop-Location
Write-Host "All checks passed."
