$ErrorActionPreference = "Stop"

param(
  [string[]]$NodosEsperados = @("nodo1", "nodo2")
)

Write-Host "Validando API /api/latest" -ForegroundColor Cyan
$latest = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/latest" -Method GET
if (-not $latest -or $latest.Count -lt $NodosEsperados.Count) {
  throw "Fallo: /api/latest no contiene al menos $($NodosEsperados.Count) nodos."
}

$nodos = $latest | ForEach-Object { $_.nodo }
foreach ($nodoEsperado in $NodosEsperados) {
  if (-not ($nodos -contains $nodoEsperado)) {
    throw "Fallo: falta $nodoEsperado en /api/latest."
  }
}

Write-Host "Validando API /api/history?limit=20" -ForegroundColor Cyan
$history = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/history?limit=20" -Method GET
if (-not $history -or $history.Count -lt $NodosEsperados.Count) {
  throw "Fallo: /api/history no tiene datos suficientes."
}

Write-Host "Validando API /api/stats" -ForegroundColor Cyan
$stats = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/stats" -Method GET
foreach ($nodoEsperado in $NodosEsperados) {
  if (-not $stats.$nodoEsperado) {
    throw "Fallo: /api/stats no incluye $nodoEsperado."
  }
}

Write-Host "Probando control de relevador por /api/control" -ForegroundColor Cyan
$bodyOn = @{ nodo = "nodo1"; estado = "1" } | ConvertTo-Json
$controlOn = Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/control" -Method POST -Body $bodyOn -ContentType "application/json"
if (-not $controlOn.ok) {
  throw "Fallo: POST /api/control no devolvio ok=true."
}

Write-Host "Validacion completada correctamente." -ForegroundColor Green
