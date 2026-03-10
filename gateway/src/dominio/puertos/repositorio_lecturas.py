from abc import ABC, abstractmethod
from typing import Dict, List

from dominio.entidades.lectura_ambiental import LecturaAmbiental


class RepositorioLecturas(ABC):
    @abstractmethod
    def guardar(self, lectura: LecturaAmbiental) -> None:
        raise NotImplementedError

    @abstractmethod
    def obtener_historial(self, limite: int) -> List[LecturaAmbiental]:
        raise NotImplementedError

    @abstractmethod
    def obtener_ultimas_por_nodo(self) -> Dict[str, LecturaAmbiental]:
        raise NotImplementedError
