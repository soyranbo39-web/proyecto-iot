from dominio.puertos.repositorio_lecturas import RepositorioLecturas


class ObtenerHistorial:
    def __init__(self, repositorio: RepositorioLecturas) -> None:
        self._repositorio = repositorio

    def ejecutar(self, limite: int) -> list[dict]:
        lecturas = self._repositorio.obtener_historial(limite)
        return [lectura.a_dict() for lectura in lecturas]
