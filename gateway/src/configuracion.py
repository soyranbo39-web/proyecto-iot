from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Configuracion:
    broker_host: str = os.getenv("BROKER_HOST", "127.0.0.1")
    broker_port: int = int(os.getenv("BROKER_PORT", "1883"))
    topic_datos: str = os.getenv("TOPIC_DATOS", "iot/ambiente/#")
    topic_control_base: str = os.getenv("TOPIC_CONTROL_BASE", "iot/control")
    archivo_datos: str = os.getenv("ARCHIVO_DATOS", "gateway/datos/lecturas.json")
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "5000"))
