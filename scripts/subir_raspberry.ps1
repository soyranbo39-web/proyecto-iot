param(
  [Parameter(Mandatory = $true)]
  [string]$RemoteHost,

  [Parameter(Mandatory = $false)]
  [string]$Usuario = "pi",

  [Parameter(Mandatory = $false)]
  [string]$RutaDestino = "/home/pi/proyecto-iot",

  [Parameter(Mandatory = $false)]
  [switch]$ConfigurarServicios = $true,

  [Parameter(Mandatory = $false)]
  [switch]$InstalarMosquitto = $true
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$origen = Join-Path $repoRoot "*"
$serviciosDir = Join-Path $repoRoot "gateway/servicios"

if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) {
  throw "No se encontro el comando ssh en tu PC. Instala OpenSSH Client de Windows."
}

if (-not (Get-Command scp -ErrorAction SilentlyContinue)) {
  throw "No se encontro el comando scp en tu PC. Instala OpenSSH Client de Windows."
}

Write-Host "Probando conectividad SSH con $Usuario@$RemoteHost..." -ForegroundColor Cyan
$sshOk = Test-NetConnection -ComputerName $RemoteHost -Port 22 -InformationLevel Quiet
if (-not $sshOk) {
  throw "No hay acceso SSH a ${RemoteHost}:22. Verifica que la Raspberry este en la misma red y SSH habilitado."
}

Write-Host "Creando carpeta destino en Raspberry..." -ForegroundColor Cyan
ssh "$Usuario@$RemoteHost" "mkdir -p $RutaDestino"

Write-Host "Subiendo archivos del proyecto..." -ForegroundColor Cyan
scp -r "$origen" "${Usuario}@${RemoteHost}:$RutaDestino/"

Write-Host "Preparando entorno Python e instalando dependencias..." -ForegroundColor Cyan
ssh "$Usuario@$RemoteHost" "set -e; cd $RutaDestino; mkdir -p gateway/datos; [ -f gateway/datos/lecturas.json ] || echo '[]' > gateway/datos/lecturas.json; python3 -m venv .venv; . .venv/bin/activate; python -m pip install --upgrade pip; pip install -r requirements.txt"

if ($InstalarMosquitto) {
  Write-Host "Instalando y habilitando Mosquitto en Raspberry..." -ForegroundColor Cyan
  ssh "$Usuario@$RemoteHost" "sudo apt-get update; sudo apt-get install -y mosquitto mosquitto-clients; sudo systemctl enable mosquitto; sudo systemctl restart mosquitto"
}

if ($ConfigurarServicios) {
  Write-Host "Copiando y activando servicios systemd..." -ForegroundColor Cyan
  scp "$serviciosDir/subscriber_iot.service" "${Usuario}@${RemoteHost}:/tmp/subscriber_iot.service"
  scp "$serviciosDir/api_iot.service" "${Usuario}@${RemoteHost}:/tmp/api_iot.service"

  $cmdServicios = @(
    "set -e"
    "sudo cp /tmp/subscriber_iot.service /etc/systemd/system/subscriber_iot.service"
    "sudo cp /tmp/api_iot.service /etc/systemd/system/api_iot.service"
    "sudo sed -i 's|^User=.*|User=$Usuario|' /etc/systemd/system/subscriber_iot.service"
    "sudo sed -i 's|^User=.*|User=$Usuario|' /etc/systemd/system/api_iot.service"
    "sudo sed -i 's|^WorkingDirectory=.*|WorkingDirectory=$RutaDestino|' /etc/systemd/system/subscriber_iot.service"
    "sudo sed -i 's|^WorkingDirectory=.*|WorkingDirectory=$RutaDestino|' /etc/systemd/system/api_iot.service"
    "sudo systemctl daemon-reload"
    "sudo systemctl enable subscriber_iot.service api_iot.service"
    "sudo systemctl restart subscriber_iot.service api_iot.service"
    "sudo systemctl --no-pager --full status subscriber_iot.service | head -n 12"
    "sudo systemctl --no-pager --full status api_iot.service | head -n 12"
  ) -join "`n"

  ssh "$Usuario@$RemoteHost" $cmdServicios
}

Write-Host "Despliegue completado en ${Usuario}@${RemoteHost}:$RutaDestino" -ForegroundColor Green
Write-Host "Listo. Proyecto, dependencias y servicios quedaron configurados en Raspberry." -ForegroundColor Green
