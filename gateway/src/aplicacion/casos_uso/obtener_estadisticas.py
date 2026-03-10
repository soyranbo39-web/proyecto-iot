from collections import defaultdict
from statistics import mean

from dominio.puertos.repositorio_lecturas import RepositorioLecturas


class ObtenerEstadisticas:
    def __init__(self, repositorio: RepositorioLecturas) -> None:
        self._repositorio = repositorio

    def ejecutar(self, limite: int = 200) -> dict:
        lecturas = self._repositorio.obtener_historial(limite)
        acumulado = defaultdict(lambda: {"temperatura": [], "humedad": [], "luz": []})

        for lectura in lecturas:
            nodo = acumulado[lectura.nodo]
            nodo["temperatura"].append(lectura.temperatura)
            nodo["humedad"].append(lectura.humedad)
            nodo["luz"].append(lectura.luz)

        resultado = {}
        for nodo, metricas in acumulado.items():
            resultado[nodo] = {
                clave: {
                    "min": min(valores),
                    "max": max(valores),
                    "promedio": round(mean(valores), 2),
                }
                for clave, valores in metricas.items()
                if valores
            }
        return resultado
