from abc import ABC, abstractmethod


class PublicadorControl(ABC):
    @abstractmethod
    def publicar_comando(self, nodo: str, comando: str) -> None:
        raise NotImplementedError
