param(
  [Parameter(Mandatory = $true)]
  [ValidateSet("nodo1", "nodo2", "nodo3")]
  [string]$Nodo
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$origen = Join-Path $repoRoot "esp32/nodo_ambiental/config_$Nodo.h"
$destino = Join-Path $repoRoot "esp32/nodo_ambiental/config_nodo.h"

if (-not (Test-Path $origen)) {
  throw "No existe el archivo de configuracion para ${Nodo}: $origen"
}

Copy-Item -Path $origen -Destination $destino -Force
Write-Host "Configuracion activa aplicada para $Nodo en config_nodo.h" -ForegroundColor Green
