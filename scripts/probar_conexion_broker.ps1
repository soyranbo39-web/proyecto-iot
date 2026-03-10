param(
  [Parameter(Mandatory = $true)]
  [string]$BrokerHost
)

$ErrorActionPreference = "Stop"

Write-Host "Probando conectividad a $BrokerHost" -ForegroundColor Cyan
ping $BrokerHost

Write-Host "Probando puerto 1883" -ForegroundColor Cyan
Test-NetConnection -ComputerName $BrokerHost -Port 1883
