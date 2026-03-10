# Sistema de Monitoreo Ambiental IoT

Proyecto integrador de monitoreo ambiental con nodos ESP32, broker MQTT, gateway en Raspberry Pi, API REST Flask y dashboard web en tiempo real.

## Objetivo

Implementar un sistema IoT de extremo a extremo que permita:

- Adquisicion de datos ambientales (temperatura, humedad y luz).
- Control de relevadores por MQTT en tiempo real.
- Visualizacion en dashboard web con actualizacion automatica.
- Analisis historico y estadistico por nodo.

## Estructura del repositorio

```text
proyecto-iot/
├── esp32/                  # Codigo Arduino/ESP32
├── gateway/                # API Flask + Subscriber MQTT + persistencia
├── dashboard/              # Frontend web
├── docs/                   # Arquitectura, diagrama y reporte tecnico
├── scripts/                # Automatizaciones PowerShell
├── simulacion/             # Simulador de nodos
├── tests/                  # Pruebas unitarias
├── requirements.txt        # Dependencias Python
├── docker-compose.yml      # Entorno local con contenedores
└── README.md
```

## Arquitectura

- Descripcion detallada: `docs/arquitectura.md`
- Diagrama de arquitectura: `docs/diagrama_arquitectura.md`

Resumen de capas:

1. Nodos ESP32: lectura de sensores y accionamiento de relay.
2. MQTT (Mosquitto): transporte de telemetria y comandos.
3. Gateway en Raspberry: subscriber + API + persistencia JSON.
4. Dashboard web: consulta API y envio de comandos.

## Requisitos

- Python 3.10 o superior
- Broker MQTT (Mosquitto)
- Windows PowerShell 5.1+ (scripts)
- ESP32 + DHT11/DHT22 + LDR + modulo de relevador
- Raspberry Pi (opcional para despliegue final)

## Instalacion (desarrollo local)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuracion de ESP32

Archivo base: `esp32/nodo_ambiental/config_nodo.h`

Campos clave:

- `WIFI_SSID`
- `WIFI_PASSWORD`
- `MQTT_SERVER`
- `MQTT_PORT`
- `NODO_ID` (`nodo1`, `nodo2`, `nodo3`, ...)
- Pines y tipo DHT (`PIN_DHT`, `PIN_LDR`, `PIN_RELAY`, `TIPO_DHT`)

Atajo para seleccionar nodo:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\seleccionar_nodo.ps1 -Nodo nodo1
```

## Funcionalidades implementadas en firmware ESP32

- Publicacion periodica cada 5s en `iot/ambiente/<nodo>`.
- Payload JSON con `temperatura`, `humedad`, `luz`, `relay`, `modo_relay`, `nodo`.
- Suscripcion a `iot/control/<nodo>` para control remoto de relevador.
- Modo manual (`1`, `0`, `MANUAL`) y modo automatico (`AUTO`) para relay.
- Logica automatica por umbrales de temperatura/luz con histeresis.

## Ejecucion del backend

Terminal 1:

```powershell
python gateway/src/main_subscriber.py
```

Terminal 2:

```powershell
python gateway/src/main_api.py
```

Dashboard:

- Abrir `dashboard/index.html`.

## Endpoints de API

- `GET /api/latest` -> ultimas lecturas por nodo.
- `GET /api/history?limit=N` -> historial de lecturas.
- `GET /api/stats` -> min, max y promedio por nodo.
- `POST /api/control` -> control de relay via MQTT.

Ejemplo de control:

```json
{
  "nodo": "nodo1",
  "estado": "1"
}
```

## Despliegue en Raspberry Pi

### Opcion A: deteccion + despliegue automatico

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\detectar_y_subir.ps1 -Usuario pi
```

### Opcion B: despliegue directo por IP

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\subir_raspberry.ps1 -RemoteHost 192.168.1.69 -Usuario pi
```

Este proceso:

- Copia el proyecto a `/home/pi/proyecto-iot`
- Crea `.venv` e instala dependencias
- Instala/habilita Mosquitto
- Configura servicios `api_iot.service` y `subscriber_iot.service`

Verificacion rapida desde PC:

```powershell
Invoke-RestMethod -Uri "http://192.168.1.69:5000/api/latest" -Method Get | ConvertTo-Json -Depth 6
```

## Simulacion sin hardware

Levantar contenedores:

```powershell
docker compose up -d --build
```

Validar practica:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\validar_practica.ps1
```

Detener:

```powershell
docker compose down
```

## Pruebas

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## Entregables

Este repositorio incluye los entregables solicitados:

1. Repositorio de codigo fuente organizado por carpetas.
2. Documentacion completa en `README.md`.
3. Diagrama de arquitectura en `docs/diagrama_arquitectura.md`.
4. Reporte tecnico desarrollado en `docs/reporte_tecnico.md`.

## Presentacion final (guion de 15 minutos)

Checklist para demostracion en vivo:

1. Mostrar 3 nodos (o simulador de 3 nodos) publicando simultaneamente.
2. Mostrar trafico MQTT bidireccional (`iot/ambiente/*` y `iot/control/*`).
3. Mostrar dashboard actualizando automaticamente.
4. Activar/desactivar relevador desde dashboard y comprobar en nodo.
5. Mostrar endpoints `/api/latest`, `/api/history`, `/api/stats`.
6. Presentar analisis de tendencias y comparacion entre nodos.

## Nota sobre repositorio publico

Para cumplir con la entrega formal, publica esta carpeta en GitHub o GitLab como repositorio publico.
