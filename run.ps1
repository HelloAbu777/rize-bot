# R.I.Z.E botni Windows'da tezkor ishga tushirish
# Foydalanish: .\run.ps1 [dev|docker|test|lint]

param([string]$Mode = "dev")

$ErrorActionPreference = "Stop"

switch ($Mode) {
    "dev" {
        Write-Host "==> Botni lokal Python orqali ishga tushirish..." -ForegroundColor Cyan
        & ".\.venv\Scripts\python.exe" -m src.main
    }
    "docker" {
        Write-Host "==> Docker stack'ni ko'tarish..." -ForegroundColor Cyan
        docker compose up -d --build
        docker compose logs -f bot
    }
    "docker-down" {
        Write-Host "==> Docker stack'ni tushirish..." -ForegroundColor Cyan
        docker compose down
    }
    "test" {
        Write-Host "==> Testlar..." -ForegroundColor Cyan
        & ".\.venv\Scripts\python.exe" -m pytest -v
    }
    "lint" {
        Write-Host "==> Lint..." -ForegroundColor Cyan
        & ".\.venv\Scripts\python.exe" -m ruff check .
        & ".\.venv\Scripts\python.exe" -m ruff format .
    }
    default {
        Write-Host "Noma'lum rejim: $Mode" -ForegroundColor Red
        Write-Host "Foydalanish: .\run.ps1 [dev|docker|docker-down|test|lint]"
        exit 1
    }
}
