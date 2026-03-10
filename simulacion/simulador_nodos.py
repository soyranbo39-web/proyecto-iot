import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

BROKER_HOST = "mosquitto"
BROKER_PORT = 1883
NODOS = ["nodo1", "nodo2", "nodo3"]

estado_relay = dict.fromkeys(NODOS, "0")


def on_connect(cliente, _userdata, _flags, reason_code, _properties=None):
    if reason_code == 0:
        for nodo in NODOS:
            cliente.subscribe(f"iot/control/{nodo}")


def on_message(_cliente, _userdata, mensaje):
    nodo = mensaje.topic.split("/")[-1]
    comando = mensaje.payload.decode("utf-8").strip()
    if comando in {"0", "1"} and nodo in estado_relay:
        estado_relay[nodo] = comando


def generar_lectura(nodo: str) -> dict:
    return {
        "nodo": nodo,
        "temperatura": round(random.uniform(18.0, 33.0), 2),
        "humedad": round(random.uniform(35.0, 85.0), 2),
        "luz": round(random.uniform(10.0, 100.0), 2),
        "relay": estado_relay[nodo],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def main() -> None:
    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="simulador-nodos")
    cliente.on_connect = on_connect
    cliente.on_message = on_message
    cliente.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    cliente.loop_start()

    try:
        while True:
            for nodo in NODOS:
                payload = generar_lectura(nodo)
                cliente.publish(f"iot/ambiente/{nodo}", json.dumps(payload), qos=1)
            time.sleep(5)
    except KeyboardInterrupt:
        pass
    finally:
        cliente.loop_stop()
        cliente.disconnect()


if __name__ == "__main__":
    main()
