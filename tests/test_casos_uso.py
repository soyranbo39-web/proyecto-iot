import unittest
from pathlib import Path

import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))
sys.path.append(str(Path(__file__).resolve().parents[1] / "gateway" / "src"))

from gateway.src.aplicacion.casos_uso.enviar_comando_relevador import EnviarComandoRelevador
from gateway.src.aplicacion.casos_uso.obtener_estadisticas import ObtenerEstadisticas
from gateway.src.dominio.entidades.lectura_ambiental import LecturaAmbiental


class PublicadorFalso:
    def __init__(self) -> None:
        self.llamadas = []

    def publicar_comando(self, nodo: str, comando: str) -> None:
        self.llamadas.append((nodo, comando))


class RepositorioFalso:
    def __init__(self, lecturas) -> None:
        self._lecturas = lecturas

    def guardar(self, lectura):
        raise NotImplementedError

    def obtener_historial(self, limite: int):
        return self._lecturas[-limite:]

    def obtener_ultimas_por_nodo(self):
        raise NotImplementedError


class TestCasosUso(unittest.TestCase):
    def test_enviar_comando_valido(self) -> None:
        publicador = PublicadorFalso()
        caso_uso = EnviarComandoRelevador(publicador)

        caso_uso.ejecutar("nodo1", "1")

        self.assertEqual(publicador.llamadas, [("nodo1", "1")])

    def test_enviar_comando_invalido(self) -> None:
        publicador = PublicadorFalso()
        caso_uso = EnviarComandoRelevador(publicador)

        with self.assertRaises(ValueError):
            caso_uso.ejecutar("nodo1", "encender")

    def test_obtener_estadisticas(self) -> None:
        lecturas = [
            LecturaAmbiental.desde_payload(
                {"nodo": "nodo1", "temperatura": 20, "humedad": 50, "luz": 30}
            ),
            LecturaAmbiental.desde_payload(
                {"nodo": "nodo1", "temperatura": 24, "humedad": 60, "luz": 40}
            ),
        ]
        repo = RepositorioFalso(lecturas)
        caso_uso = ObtenerEstadisticas(repo)

        stats = caso_uso.ejecutar(limite=10)
        self.assertEqual(stats["nodo1"]["temperatura"]["min"], 20)
        self.assertEqual(stats["nodo1"]["temperatura"]["max"], 24)
        self.assertEqual(stats["nodo1"]["temperatura"]["promedio"], 22)


if __name__ == "__main__":
    unittest.main()
