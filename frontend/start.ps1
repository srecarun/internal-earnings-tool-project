$ErrorActionPreference = "Stop"

if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
  Write-Error "npm is not installed. Install Node.js LTS, then rerun this script."
}

if (-not (Test-Path "node_modules")) {
  Write-Host "Installing frontend dependencies..."
  npm install
}

if (-not (Test-Path ".env.local")) {
  Copy-Item .env.local.example .env.local
}

Write-Host "Starting frontend on http://localhost:3000 ..."
npm run dev
