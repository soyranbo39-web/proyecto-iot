$ErrorActionPreference = "Stop"

$prefijosRaspberry = @("B8-27-EB", "DC-A6-32", "E4-5F-01", "2C-CF-67", "D8-3A-DD")

function Obtener-SubredesLocales {
  $interfacesActivas = Get-NetIPConfiguration |
    Where-Object {
      $_.IPv4Address -and
      $_.NetAdapter.Status -eq "Up" -and
      $_.IPv4DefaultGateway
    } |
    Select-Object -ExpandProperty InterfaceAlias

  $ips = Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object {
      $interfacesActivas -contains $_.InterfaceAlias -and
      $_.IPAddress -notlike "127.*" -and
      $_.IPAddress -notlike "169.254.*" -and
      $_.IPAddress -notlike "0.*" -and
      $_.PrefixLength -ge 16
    }

  $subredes = @{}
  foreach ($ip in $ips) {
    $partes = $ip.IPAddress.Split('.')
    if ($partes.Length -eq 4) {
      $clave = "{0}.{1}.{2}" -f $partes[0], $partes[1], $partes[2]
      $subredes[$clave] = $true
    }
  }

  return $subredes.Keys
}

function Barrer-Subred([string]$subred) {
  Write-Host "Escaneando $subred.0/24 ..." -ForegroundColor Cyan
  1..254 | ForEach-Object {
    $ip = "$subred.$_"
    Test-Connection -ComputerName $ip -Count 1 -Quiet -ErrorAction SilentlyContinue | Out-Null
  }
}

$subredes = Obtener-SubredesLocales
if (-not $subredes -or $subredes.Count -eq 0) {
  Write-Host "No se detectaron subredes IPv4 locales." -ForegroundColor Yellow
  exit 1
}

foreach ($subred in $subredes) {
  Barrer-Subred -subred $subred
}

$vecinos = Get-NetNeighbor -AddressFamily IPv4 |
  Where-Object { $_.State -ne "Unreachable" -and $_.LinkLayerAddress -and $_.IPAddress -notlike "224.*" }

$candidatos = @()
foreach ($v in $vecinos) {
  $mac = $v.LinkLayerAddress.ToUpper()
  $esRaspberry = $false
  foreach ($pref in $prefijosRaspberry) {
    if ($mac.StartsWith($pref)) {
      $esRaspberry = $true
      break
    }
  }

  if ($esRaspberry) {
    $candidatos += [PSCustomObject]@{
      IP = $v.IPAddress
      MAC = $v.LinkLayerAddress
      Interfaz = $v.InterfaceAlias
      Estado = $v.State
    }
  }
}

if ($candidatos.Count -gt 0) {
  Write-Host "Posibles Raspberry detectadas:" -ForegroundColor Green
  $candidatos | Format-Table -AutoSize
  exit 0
}

Write-Host "No se detecto una Raspberry por MAC en la tabla ARP/Neighbor." -ForegroundColor Yellow
Write-Host "Sugerencia: conecta la Raspberry al mismo router WiFi/Ethernet o asigna IP estatica en eth0." -ForegroundColor Yellow
exit 2
