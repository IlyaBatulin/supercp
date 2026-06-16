# Запуск стека мониторинга SUPERCP (Windows)
$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $PSScriptRoot
$ComposeDir = Join-Path $Repo "lr11_monitoring"

Write-Host "=== SUPERCP: мониторинг ===" -ForegroundColor Cyan

# Docker
try {
    docker info 2>$null | Out-Null
} catch {
    Write-Host "ОШИБКА: Docker Desktop не запущен. Запустите Docker Desktop и повторите." -ForegroundColor Red
    exit 1
}

# Django /metrics
try {
    $r = Invoke-WebRequest -Uri "http://127.0.0.1:8000/metrics" -UseBasicParsing -TimeoutSec 3
    Write-Host "OK  Django /metrics на :8000" -ForegroundColor Green
} catch {
    Write-Host "WARN Django не отвечает на :8000/metrics" -ForegroundColor Yellow
    Write-Host "     Запустите: python manage.py runserver 127.0.0.1:8000" -ForegroundColor Yellow
}

Push-Location $ComposeDir
try {
    docker compose up -d
    Write-Host "OK  docker compose up -d" -ForegroundColor Green
    Start-Sleep -Seconds 4
    docker compose restart prometheus 2>$null
} finally {
    Pop-Location
}

Write-Host ""
Write-Host "Ссылки:" -ForegroundColor Cyan
Write-Host "  Prometheus targets: http://127.0.0.1:9090/targets"
Write-Host "  Grafana SUPERCP:      http://127.0.0.1:3001  (admin / admin)"
Write-Host "  Дашборд LR11:         http://127.0.0.1:3001/d/lr11-cluster-quality"
Write-Host "  Django metrics:       http://127.0.0.1:8000/metrics"
Write-Host ""

Set-Location $Repo
python scripts/check_monitoring.py
