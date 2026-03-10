import paho.mqtt.client as mqtt

from dominio.puertos.publicador_control import PublicadorControl


class PublicadorMQTT(PublicadorControl):
    def __init__(self, host: str, puerto: int, topic_control_base: str) -> None:
        self._topic_control_base = topic_control_base.rstrip("/")
        self._cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self._cliente.connect(host, puerto, keepalive=60)
        self._cliente.loop_start()

    def publicar_comando(self, nodo: str, comando: str) -> None:
        topic = f"{self._topic_control_base}/{nodo}"
        self._cliente.publish(topic, comando, qos=1)
