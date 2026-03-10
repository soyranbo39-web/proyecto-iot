param(
  [Parameter(Mandatory = $false)]
  [string]$Usuario = "pi",

  [Parameter(Mandatory = $false)]
  [string]$RutaDestino = "/home/pi/proyecto-iot"
)

$ErrorActionPreference = "Stop"

$cfg = Get-NetIPConfiguration |
  Where-Object { $_.NetAdapter.Status -eq "Up" -and $_.IPv4Address -and $_.IPv4DefaultGateway } |
  Select-Object -First 1

if (-not $cfg) {
  throw "No hay una interfaz IPv4 activa con gateway."
}

$miIp = $cfg.IPv4Address.IPAddress
$partes = $miIp.Split('.')
$prefijo = "$($partes[0]).$($partes[1]).$($partes[2])"

Write-Host "PC en $miIp, escaneando $prefijo.0/24" -ForegroundColor Cyan

$activos = New-Object System.Collections.Generic.List[string]
1..254 | ForEach-Object {
  $ip = "$prefijo.$_"
  if ($ip -ne $miIp -and (Test-Connection -ComputerName $ip -Count 1 -Quiet -ErrorAction SilentlyContinue)) {
    [void]$activos.Add($ip)
  }
}

if ($activos.Count -eq 0) {
  throw "No se detectaron hosts activos en la subred."
}

$sshDisponibles = @()
foreach ($ip in $activos) {
  $ok = Test-NetConnection -ComputerName $ip -Port 22 -InformationLevel Quiet -WarningAction SilentlyContinue
  if ($ok) {
    $sshDisponibles += $ip
  }
}

if ($sshDisponibles.Count -eq 0) {
  throw "No hay hosts con SSH abierto. Habilita SSH en Raspberry y reintenta."
}

$hostObjetivo = $null
if ($sshDisponibles.Count -eq 1) {
  $hostObjetivo = $sshDisponibles[0]
} else {
  Write-Host "Hosts con SSH detectados:" -ForegroundColor Yellow
  $sshDisponibles | ForEach-Object { Write-Host " - $_" }
  $hostObjetivo = Read-Host "Indica la IP de la Raspberry"
}

if ([string]::IsNullOrWhiteSpace($hostObjetivo)) {
  throw "No se selecciono IP objetivo."
}

$scriptSubida = Join-Path $PSScriptRoot "subir_raspberry.ps1"
& $scriptSubida -RemoteHost $hostObjetivo -Usuario $Usuario -RutaDestino $RutaDestino

Write-Host "Despliegue completado." -ForegroundColor Green
Write-Host "Puedes arrancar servicios con:"
Write-Host "powershell -ExecutionPolicy Bypass -File .\scripts\arrancar_todo.ps1 -BrokerHost $hostObjetivo"
