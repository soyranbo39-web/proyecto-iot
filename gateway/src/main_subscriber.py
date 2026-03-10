import logging

from configuracion import Configuracion
from infraestructura.mqtt.subscriber_mqtt import SubscriberMQTT
from infraestructura.persistencia.repositorio_json import RepositorioJSON

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

if __name__ == "__main__":
    config = Configuracion()
    repositorio = RepositorioJSON(config.archivo_datos)
    subscriber = SubscriberMQTT(
        host=config.broker_host,
        puerto=config.broker_port,
        topic=config.topic_datos,
        repositorio=repositorio,
    )
    subscriber.ejecutar()
