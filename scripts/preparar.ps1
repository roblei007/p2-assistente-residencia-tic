# Prepara o ambiente no Windows. Uso, na raiz do projeto:  .\scripts\preparar.ps1
# Se o PowerShell bloquear: powershell -ExecutionPolicy Bypass -File .\scripts\preparar.ps1
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
if (-not (Test-Path ".venv\Scripts\python.exe")) { python -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install --quiet -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar as dependencias." }
if (-not (Test-Path ".env")) { Copy-Item .env.example .env; Write-Host "Criado .env: preencha GEMINI_API_KEY." }
& .\.venv\Scripts\python.exe -m pytest -q
Write-Host "Ative o ambiente com: .\.venv\Scripts\Activate.ps1"
