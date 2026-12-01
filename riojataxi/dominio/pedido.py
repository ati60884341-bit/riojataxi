"""Pedido de taxi y las reglas que controlan sus cambios de estado."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Tuple

from .errores import TransicionInvalida
from .ubicacion import Ubicacion


class EstadoPedido(str, Enum):
    BUSCANDO = "Buscando taxi"
    ACEPTADO = "Aceptado"
    EN_CURSO = "En curso"
    FINALIZADO = "Finalizado"
    CANCELADO = "Cancelado"


# Transiciones permitidas: estado actual -> estados a los que puede pasar.
TRANSICIONES = {
    EstadoPedido.BUSCANDO: {EstadoPedido.ACEPTADO, EstadoPedido.CANCELADO},
    EstadoPedido.ACEPTADO: {EstadoPedido.EN_CURSO, EstadoPedido.CANCELADO},
    EstadoPedido.EN_CURSO: {EstadoPedido.FINALIZADO},
    EstadoPedido.FINALIZADO: set(),
    EstadoPedido.CANCELADO: set(),
}

ESTADOS_ACTIVOS = {EstadoPedido.BUSCANDO, EstadoPedido.ACEPTADO, EstadoPedido.EN_CURSO}


@dataclass
class Pedido:
    id: str
    pasajero_id: str
    origen: Ubicacion
    destino: Ubicacion
    tarifa_estimada: float
    estado: EstadoPedido = EstadoPedido.BUSCANDO
    conductor_id: Optional[str] = None
    rechazado_por: set = field(default_factory=set)
    historial: List[Tuple[EstadoPedido, datetime]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.historial:
            self.historial.append((self.estado, datetime.now()))

    @property
    def activo(self) -> bool:
        return self.estado in ESTADOS_ACTIVOS

    def _cambiar_a(self, nuevo: EstadoPedido) -> None:
        if nuevo not in TRANSICIONES[self.estado]:
            raise TransicionInvalida(
                f"No se puede pasar de '{self.estado.value}' a '{nuevo.value}'."
            )
        self.estado = nuevo
        self.historial.append((nuevo, datetime.now()))

    def aceptar(self, conductor_id: str) -> None:
        self._cambiar_a(EstadoPedido.ACEPTADO)
        self.conductor_id = conductor_id

    def iniciar(self) -> None:
        self._cambiar_a(EstadoPedido.EN_CURSO)

    def finalizar(self) -> None:
        self._cambiar_a(EstadoPedido.FINALIZADO)

    def cancelar(self) -> None:
        self._cambiar_a(EstadoPedido.CANCELADO)
