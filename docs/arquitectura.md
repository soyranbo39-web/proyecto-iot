# Arquitectura del Sistema IoT

## Capas principales

1. Sensores (3+ nodos ESP32): capturan temperatura, humedad y luminosidad; ejecutan control de relevador.
2. Comunicacion MQTT: transporte bidireccional de datos y comandos.
3. Gateway (Raspberry Pi): Mosquitto, subscriber Python, almacenamiento JSON y API REST.
4. Visualizacion: panel web HTML/CSS/JS con graficas y controles.

## Flujo de datos

`ESP32 -> Broker MQTT -> Suscriptor Python -> JSON -> API Flask -> Panel web`

## Flujo de control

`Panel web -> API Flask -> Broker MQTT -> ESP32 -> Relevador`

## Aplicacion de Clean Architecture en gateway

- `dominio`: entidades y puertos abstractos.
- `aplicacion`: casos de uso independientes de infraestructura.
- `infraestructura`: adaptadores MQTT y persistencia JSON.
- `presentacion`: API HTTP Flask.
