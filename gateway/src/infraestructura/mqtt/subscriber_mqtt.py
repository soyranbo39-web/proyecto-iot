import json
import logging

import paho.mqtt.client as mqtt

from dominio.entidades.lectura_ambiental import LecturaAmbiental
from dominio.puertos.repositorio_lecturas import RepositorioLecturas

logger = logging.getLogger(__name__)


class SubscriberMQTT:
    def __init__(self, host: str, puerto: int, topic: str, repositorio: RepositorioLecturas) -> None:
        self._host = host
        self._puerto = puerto
        self._topic = topic
        self._repositorio = repositorio
        self._cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self._cliente.on_connect = self._on_connect
        self._cliente.on_message = self._on_message

    def _on_connect(self, cliente, _userdata, _flags, rc, _properties=None) -> None:
        if rc == 0:
            logger.info("Conectado a broker MQTT")
            cliente.subscribe(self._topic)
            logger.info("Suscrito a topic: %s", self._topic)
        else:
            logger.error("Error al conectar con broker MQTT. Codigo: %s", rc)

    def _on_message(self, _cliente, _userdata, mensaje) -> None:
        try:
            payload = json.loads(mensaje.payload.decode("utf-8"))
            lectura = LecturaAmbiental.desde_payload(payload)
            self._repositorio.guardar(lectura)
            logger.info("Lectura guardada desde %s", lectura.nodo)
        except (KeyError, ValueError) as error:
            logger.warning("Mensaje invalido en topic %s: %s", mensaje.topic, error)

    def ejecutar(self) -> None:
        self._cliente.connect(self._host, self._puerto, keepalive=60)
        self._cliente.loop_forever()
