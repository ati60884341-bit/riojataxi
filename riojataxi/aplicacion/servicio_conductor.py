"""Casos de uso del conductor: HU-08, HU-09, HU-10, HU-14, HU-15, HU-16 y HU-17."""
from __future__ import annotations

from typing import List

from ..dominio import Conductor, NoAutorizado, NoEncontrado, OperacionNoPermitida, Pedido, Ubicacion
from .puertos import RepositorioPedidos, RepositorioUsuarios
from .servicio_pedidos import RADIO_BUSQUEDA_M


class ServicioConductor:
    def __init__(self, usuarios: RepositorioUsuarios, pedidos: RepositorioPedidos) -> None:
        self._usuarios = usuarios
        self._pedidos = pedidos

    def _conductor(self, conductor_id: str) -> Conductor:
        usuario = self._usuarios.obtener(conductor_id)
        if not isinstance(usuario, Conductor):
            raise NoAutorizado("Esta operación es solo para conductores.")
        return usuario

    def _pedido(self, pedido_id: str) -> Pedido:
        pedido = self._pedidos.obtener(pedido_id)
        if pedido is None:
            raise NoEncontrado("El pedido no existe.")
        return pedido

    def cambiar_disponibilidad(self, conductor_id: str, disponible: bool, ubicacion: Ubicacion | None = None) -> None:
        """HU-15: ponerse disponible o no disponible."""
        conductor = self._conductor(conductor_id)
        if disponible:
            conductor.ponerse_disponible(ubicacion)
        else:
            conductor.ponerse_no_disponible()
        self._usuarios.guardar(conductor)

    def actualizar_posicion(self, conductor_id: str, ubicacion: Ubicacion) -> None:
        conductor = self._conductor(conductor_id)
        conductor.mover_a(ubicacion)
        self._usuarios.guardar(conductor)

    def pedidos_cercanos(self, conductor_id: str) -> List[Pedido]:
        """HU-08: solo pedidos a 400 m o menos, y solo si está disponible."""
        conductor = self._conductor(conductor_id)
        if not conductor.disponible or conductor.ubicacion is None:
            return []
        return [p for p in self._pedidos.buscando_taxi()
                if conductor_id not in p.rechazado_por
                and conductor.ubicacion.distancia_a(p.origen) <= RADIO_BUSQUEDA_M]

    def aceptar(self, conductor_id: str, pedido_id: str) -> Pedido:
        """HU-09: aceptar un pedido. Al aceptar deja de estar disponible para otros."""
        conductor = self._conductor(conductor_id)
        if not conductor.disponible:
            raise OperacionNoPermitida("Ponte disponible para aceptar pedidos.")
        pedido = self._pedido(pedido_id)
        if conductor.ubicacion.distancia_a(pedido.origen) > RADIO_BUSQUEDA_M:
            raise OperacionNoPermitida(f"Solo puedes aceptar pedidos a {RADIO_BUSQUEDA_M} m o menos.")
        pedido.aceptar(conductor_id)
        conductor.ponerse_no_disponible()
        self._pedidos.guardar(pedido)
        self._usuarios.guardar(conductor)
        return pedido

    def rechazar(self, conductor_id: str, pedido_id: str) -> None:
        """HU-09: rechazar; el pedido ya no se le vuelve a mostrar."""
        self._conductor(conductor_id)
        pedido = self._pedido(pedido_id)
        pedido.rechazado_por.add(conductor_id)
        self._pedidos.guardar(pedido)

    def ubicacion_pasajero(self, conductor_id: str, pedido_id: str) -> Ubicacion:
        """HU-10: ubicación exacta, solo para el conductor asignado."""
        pedido = self._pedido(pedido_id)
        if pedido.conductor_id != conductor_id:
            raise NoAutorizado("Solo el conductor asignado ve la ubicación del pasajero.")
        return pedido.origen

    def iniciar_viaje(self, conductor_id: str, pedido_id: str) -> Pedido:
        """HU-14: marcar el inicio."""
        return self._mover_viaje(conductor_id, pedido_id, Pedido.iniciar)

    def finalizar_viaje(self, conductor_id: str, pedido_id: str) -> Pedido:
        """HU-14: marcar el fin; el conductor vuelve a estar libre."""
        pedido = self._mover_viaje(conductor_id, pedido_id, Pedido.finalizar)
        conductor = self._conductor(conductor_id)
        conductor.ponerse_disponible(pedido.destino)
        self._usuarios.guardar(conductor)
        return pedido

    def _mover_viaje(self, conductor_id, pedido_id, accion) -> Pedido:
        pedido = self._pedido(pedido_id)
        if pedido.conductor_id != conductor_id:
            raise NoAutorizado("Solo el conductor asignado puede cambiar este viaje.")
        accion(pedido)
        self._pedidos.guardar(pedido)
        return pedido

    def historial(self, usuario_id: str) -> List[Pedido]:
        """HU-16 y HU-17: viajes terminados del pasajero o del conductor."""
        return [p for p in self._pedidos.de_usuario(usuario_id) if not p.activo]
