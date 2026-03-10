from dominio.puertos.repositorio_lecturas import RepositorioLecturas


class ObtenerUltimasLecturas:
    def __init__(self, repositorio: RepositorioLecturas) -> None:
        self._repositorio = repositorio

    def ejecutar(self) -> list[dict]:
        lecturas = self._repositorio.obtener_ultimas_por_nodo()
        return [lectura.a_dict() for lectura in lecturas.values()]
