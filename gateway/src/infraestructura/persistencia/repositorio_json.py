from __future__ import annotations

import json
from pathlib import Path
from threading import Lock

from dominio.entidades.lectura_ambiental import LecturaAmbiental
from dominio.puertos.repositorio_lecturas import RepositorioLecturas


class RepositorioJSON(RepositorioLecturas):
    def __init__(self, ruta_archivo: str) -> None:
        self._ruta = Path(ruta_archivo)
        self._lock = Lock()
        self._ruta.parent.mkdir(parents=True, exist_ok=True)
        if not self._ruta.exists():
            self._ruta.write_text("[]", encoding="utf-8")

    def _leer(self) -> list[dict]:
        with self._lock:
            return json.loads(self._ruta.read_text(encoding="utf-8"))

    def _escribir(self, datos: list[dict]) -> None:
        with self._lock:
            self._ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")

    def guardar(self, lectura: LecturaAmbiental) -> None:
        datos = self._leer()
        datos.append(lectura.a_dict())
        self._escribir(datos)

    def obtener_historial(self, limite: int) -> list[LecturaAmbiental]:
        datos = self._leer()
        ultimos = datos[-max(limite, 1) :]
        return [LecturaAmbiental.desde_payload(item) for item in ultimos]

    def obtener_ultimas_por_nodo(self) -> dict[str, LecturaAmbiental]:
        datos = self._leer()
        ultimas: dict[str, LecturaAmbiental] = {}
        for item in datos:
            lectura = LecturaAmbiental.desde_payload(item)
            ultimas[lectura.nodo] = lectura
        return ultimas
