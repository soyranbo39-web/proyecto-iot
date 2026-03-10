import json
import tempfile
import unittest
from pathlib import Path

import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))
sys.path.append(str(Path(__file__).resolve().parents[1] / "gateway" / "src"))

from gateway.src.dominio.entidades.lectura_ambiental import LecturaAmbiental
from gateway.src.infraestructura.persistencia.repositorio_json import RepositorioJSON


class TestRepositorioJSON(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.archivo = Path(self.tmp_dir.name) / "lecturas.json"
        self.repo = RepositorioJSON(str(self.archivo))

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_guardar_y_obtener_historial(self) -> None:
        self.repo.guardar(
            LecturaAmbiental.desde_payload(
                {
                    "nodo": "nodo1",
                    "temperatura": 22.4,
                    "humedad": 61,
                    "luz": 45,
                }
            )
        )

        historial = self.repo.obtener_historial(10)
        self.assertEqual(len(historial), 1)
        self.assertEqual(historial[0].nodo, "nodo1")

    def test_obtener_ultimas_por_nodo(self) -> None:
        self.repo.guardar(
            LecturaAmbiental.desde_payload(
                {"nodo": "nodo1", "temperatura": 20, "humedad": 50, "luz": 30}
            )
        )
        self.repo.guardar(
            LecturaAmbiental.desde_payload(
                {"nodo": "nodo1", "temperatura": 21, "humedad": 55, "luz": 32}
            )
        )
        self.repo.guardar(
            LecturaAmbiental.desde_payload(
                {"nodo": "nodo2", "temperatura": 19, "humedad": 60, "luz": 40}
            )
        )

        ultimas = self.repo.obtener_ultimas_por_nodo()
        self.assertEqual(set(ultimas.keys()), {"nodo1", "nodo2"})
        self.assertEqual(ultimas["nodo1"].temperatura, 21)

    def test_archivo_json_valido(self) -> None:
        self.repo.guardar(
            LecturaAmbiental.desde_payload(
                {
                    "nodo": "nodo3",
                    "temperatura": 18.5,
                    "humedad": 48,
                    "luz": 75,
                }
            )
        )
        contenido = json.loads(self.archivo.read_text(encoding="utf-8"))
        self.assertIsInstance(contenido, list)


if __name__ == "__main__":
    unittest.main()
