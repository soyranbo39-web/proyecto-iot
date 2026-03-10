from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict


@dataclass(frozen=True)
class LecturaAmbiental:
    nodo: str
    temperatura: float
    humedad: float
    luz: float
    relay: str
    timestamp: str

    @staticmethod
    def desde_payload(payload: Dict[str, Any]) -> "LecturaAmbiental":
        return LecturaAmbiental(
            nodo=str(payload["nodo"]),
            temperatura=float(payload["temperatura"]),
            humedad=float(payload["humedad"]),
            luz=float(payload["luz"]),
            relay=str(payload.get("relay", "0")),
            timestamp=payload.get("timestamp")
            or datetime.now(timezone.utc).isoformat(),
        )

    def a_dict(self) -> Dict[str, Any]:
        return asdict(self)
