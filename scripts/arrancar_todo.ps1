param(
  [Parameter(Mandatory = $false)]
  [string]$BrokerHost,

  [Parameter(Mandatory = $false)]
  [int]$BrokerPort = 1883,

  [Parameter(Mandatory = $false)]
  [string]$PythonExe = "C:/Users/kalex/AppData/Local/Microsoft/WindowsApps/python3.11.exe"
)

$ErrorActionPreference = "Stop"

if (-not $BrokerHost) {
  $BrokerHost = Read-Host "Ingresa la IP Ethernet de la Raspberry (ej. 192.168.1.120)"
}

if ([string]::IsNullOrWhiteSpace($BrokerHost)) {
  throw "Debes indicar una IP valida de broker MQTT."
}

Write-Host "Usando broker MQTT en $BrokerHost`:$BrokerPort" -ForegroundColor Cyan

$repoRoot = Split-Path -Parent $PSScriptRoot
$subscriberCmd = "$env:BROKER_HOST='$BrokerHost'; $env:BROKER_PORT='$BrokerPort'; Set-Location '$repoRoot'; & '$PythonExe' 'gateway/src/main_subscriber.py'"
$apiCmd = "$env:BROKER_HOST='$BrokerHost'; $env:BROKER_PORT='$BrokerPort'; Set-Location '$repoRoot'; & '$PythonExe' 'gateway/src/main_api.py'"

Start-Process powershell -ArgumentList "-NoExit", "-Command", $subscriberCmd | Out-Null
Start-Process powershell -ArgumentList "-NoExit", "-Command", $apiCmd | Out-Null

Write-Host "Se abrieron dos terminales: Subscriber MQTT y API Flask." -ForegroundColor Green
Write-Host "Ahora abre dashboard/index.html en tu navegador." -ForegroundColor Green
