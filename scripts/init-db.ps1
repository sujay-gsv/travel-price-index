# Create tables, load the route basket, and collect prices once.
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Push-Location "$root\backend"
& .\.venv\Scripts\python.exe -m app.init_db
& .\.venv\Scripts\python.exe -m app.pipeline.run
Pop-Location
