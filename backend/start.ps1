$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
  Write-Host "Creating virtual environment..."
  if (Get-Command py -ErrorAction SilentlyContinue) {
    py -m venv .venv
  } else {
    & 'C:\Users\aruns\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m venv .venv
  }
}

Write-Host "Activating virtual environment..."
& .\.venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..."
pip install -r requirements.txt

if (-not (Test-Path ".env")) {
  Copy-Item .env.example .env
}

Write-Host "Starting backend on http://localhost:8000 ..."
uvicorn app.main:app --reload --port 8000
