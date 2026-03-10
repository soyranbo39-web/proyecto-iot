$ErrorActionPreference = "Stop"

Set-Location (Split-Path -Parent $PSScriptRoot)

Write-Host "Levantando stack de simulacion..." -ForegroundColor Cyan
docker compose up -d --build

Write-Host "Esperando inicializacion de servicios..." -ForegroundColor Cyan
Start-Sleep -Seconds 12

Write-Host "Ejecutando validacion funcional..." -ForegroundColor Cyan
powershell -ExecutionPolicy Bypass -File .\scripts\validar_practica.ps1

Write-Host "Simulacion completada con exito." -ForegroundColor Green
Write-Host "Para detener: docker compose down" -ForegroundColor Yellow
