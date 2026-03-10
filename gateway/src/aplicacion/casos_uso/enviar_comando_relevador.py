from dominio.puertos.publicador_control import PublicadorControl


class EnviarComandoRelevador:
    def __init__(self, publicador: PublicadorControl) -> None:
        self._publicador = publicador

    def ejecutar(self, nodo: str, estado: str) -> None:
        if estado not in {"0", "1"}:
            raise ValueError("El estado debe ser '0' (OFF) o '1' (ON).")
        self._publicador.publicar_comando(nodo=nodo, comando=estado)
