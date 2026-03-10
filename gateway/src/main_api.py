from aplicacion.casos_uso.enviar_comando_relevador import EnviarComandoRelevador
from aplicacion.casos_uso.obtener_estadisticas import ObtenerEstadisticas
from aplicacion.casos_uso.obtener_historial import ObtenerHistorial
from aplicacion.casos_uso.obtener_ultimas_lecturas import ObtenerUltimasLecturas
from configuracion import Configuracion
from infraestructura.mqtt.publicador_mqtt import PublicadorMQTT
from infraestructura.persistencia.repositorio_json import RepositorioJSON
from presentacion.api.fabrica_app import crear_app

config = Configuracion()
repositorio = RepositorioJSON(config.archivo_datos)
publicador = PublicadorMQTT(config.broker_host, config.broker_port, config.topic_control_base)

app = crear_app(
    caso_uso_ultimas=ObtenerUltimasLecturas(repositorio),
    caso_uso_historial=ObtenerHistorial(repositorio),
    caso_uso_estadisticas=ObtenerEstadisticas(repositorio),
    caso_uso_control=EnviarComandoRelevador(publicador),
)

if __name__ == "__main__":
    app.run(host=config.api_host, port=config.api_port, debug=False)
