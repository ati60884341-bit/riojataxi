"""Casos de uso del pasajero: HU-05, HU-06, HU-07, HU-11, HU-12 y HU-13."""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import List, Optional

from ..dominio import (CalculadoraTarifa, Conductor, DatosInvalidos, NoAutorizado, NoEncontrado,
                       OperacionNoPermitida, Pasajero, Pedido, Ubicacion)
from .puertos import RepositorioPedidos, RepositorioUsuarios

RADIO_BUSQUEDA_M = 400


@dataclass(frozen=True)
class DatosConductor:
    """Lo que el pasajero ve del conductor asignado (HU-13)."""
    nombre: str
    placa: str
    modelo: str
    color: str


class ServicioPedidos:
    def __init__(self, usuarios: RepositorioUsuarios, pedidos: RepositorioPedidos,
                 tarifas: CalculadoraTarifa | None = None) -> None:
        self._usuarios = usuarios
        self._pedidos = pedidos
        self._tarifas = tarifas or CalculadoraTarifa()

    def _pasajero(self, pasajero_id: str) -> Pasajero:
        usuario = self._usuarios.obtener(pasajero_id)
        if not isinstance(usuario, Pasajero):
            raise NoAutorizado("Solo un pasajero puede pedir un taxi.")
        return usuario

    def cotizar(self, origen: Ubicacion, destino: Ubicacion) -> float:
        """HU-12: tarifa aproximada antes de confirmar."""
        return self._tarifas.estimar(origen, destino)

    def taxis_cercanos(self, ubicacion: Ubicacion) -> List[Conductor]:
        """HU-06: taxis libres a 400 m o menos, del más cercano al más lejano."""
        cercanos = [c for c in self._usuarios.conductores_disponibles()
                    if c.ubicacion and c.ubicacion.distancia_a(ubicacion) <= RADIO_BUSQUEDA_M]
        return sorted(cercanos, key=lambda c: c.ubicacion.distancia_a(ubicacion))

    def pedir_taxi(self, pasajero_id: str, origen: Optional[Ubicacion], destino: Ubicacion) -> Pedido:
        """HU-05: pedir un taxi desde la ubicación actual."""
        self._pasajero(pasajero_id)
        if origen is None:
            raise DatosInvalidos("Activa el GPS para pedir un taxi desde tu ubicación.")
        if self._pedidos.activo_de_pasajero(pasajero_id):
            raise OperacionNoPermitida("Ya tienes un pedido activo.")
        pedido = Pedido(str(uuid.uuid4()), pasajero_id, origen, destino, self.cotizar(origen, destino))
        self._pedidos.guardar(pedido)
        return pedido

    def cancelar(self, pasajero_id: str, pedido_id: str) -> Pedido:
        """HU-07: cancelar antes de que el taxi llegue."""
        pedido = self._pedido_propio(pasajero_id, pedido_id)
        pedido.cancelar()
        self._pedidos.guardar(pedido)
        return pedido

    def seguimiento(self, pasajero_id: str, pedido_id: str) -> tuple[Optional[Ubicacion], Optional[float]]:
        """HU-11: posición del taxi asignado y distancia que le falta."""
        pedido = self._pedido_propio(pasajero_id, pedido_id)
        if pedido.conductor_id is None:
            return None, None
        conductor = self._usuarios.obtener(pedido.conductor_id)
        if conductor.ubicacion is None:
            return None, None
        return conductor.ubicacion, conductor.ubicacion.distancia_a(pedido.origen)

    def datos_conductor(self, pasajero_id: str, pedido_id: str) -> DatosConductor:
        """HU-13: nombre, placa, modelo y color del taxi asignado."""
        pedido = self._pedido_propio(pasajero_id, pedido_id)
        if pedido.conductor_id is None:
            raise OperacionNoPermitida("El pedido aún no tiene conductor asignado.")
        c = self._usuarios.obtener(pedido.conductor_id)
        return DatosConductor(c.nombre, c.vehiculo.placa, c.vehiculo.modelo, c.vehiculo.color)

    def _pedido_propio(self, pasajero_id: str, pedido_id: str) -> Pedido:
        pedido = self._pedidos.obtener(pedido_id)
        if pedido is None:
            raise NoEncontrado("El pedido no existe.")
        if pedido.pasajero_id != pasajero_id:
            raise NoAutorizado("No puedes ver ni cambiar el pedido de otra persona.")
        return pedido
