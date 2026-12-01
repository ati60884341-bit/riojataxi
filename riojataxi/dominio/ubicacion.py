"""Ubicación geográfica y cálculo de distancias."""
from __future__ import annotations

import math
from dataclasses import dataclass

from .errores import DatosInvalidos

RADIO_TIERRA_M = 6_371_000


@dataclass(frozen=True)
class Ubicacion:
    """Punto en el mapa (latitud y longitud en grados decimales).

    Es un objeto de valor: inmutable y comparable por sus datos.
    """

    latitud: float
    longitud: float

    def __post_init__(self) -> None:
        if not -90 <= self.latitud <= 90:
            raise DatosInvalidos("La latitud debe estar entre -90 y 90.")
        if not -180 <= self.longitud <= 180:
            raise DatosInvalidos("La longitud debe estar entre -180 y 180.")

    def distancia_a(self, otra: "Ubicacion") -> float:
        """Distancia en metros sobre la superficie terrestre (fórmula de Haversine)."""
        lat1, lat2 = math.radians(self.latitud), math.radians(otra.latitud)
        dlat = lat2 - lat1
        dlon = math.radians(otra.longitud - self.longitud)
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        return 2 * RADIO_TIERRA_M * math.asin(math.sqrt(a))
