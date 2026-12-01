"""Cálculo de la tarifa aproximada (HU-12).

Los montos son parámetros de configuración del proyecto académico, no tarifas
reales de una empresa: banderazo + costo por kilómetro, con una tarifa mínima.
La distancia en línea recta se multiplica por un factor de ruta, porque el
taxi no viaja en línea recta por la ciudad.
"""
from __future__ import annotations

from dataclasses import dataclass

from .ubicacion import Ubicacion


@dataclass(frozen=True)
class CalculadoraTarifa:
    banderazo: float = 3.00      # soles
    por_km: float = 1.20         # soles por kilómetro
    minima: float = 5.00         # soles
    factor_ruta: float = 1.30    # recorrido real / línea recta

    def estimar(self, origen: Ubicacion, destino: Ubicacion) -> float:
        km = origen.distancia_a(destino) * self.factor_ruta / 1000
        monto = max(self.minima, self.banderazo + km * self.por_km)
        return round(monto * 2) / 2   # redondeo a S/ 0.50, como se cobra en la calle
