"""Repositorios en memoria: rápidos y aislados, usados en las pruebas unitarias."""
from __future__ import annotations

import copy
from typing import Dict, List, Optional

from ..aplicacion.puertos import RepositorioPedidos, RepositorioUsuarios
from ..dominio import Conductor, Pedido, Usuario


class UsuariosEnMemoria(RepositorioUsuarios):
    def __init__(self) -> None:
        self._datos: Dict[str, Usuario] = {}

    def guardar(self, usuario: Usuario) -> None:
        self._datos[usuario.id] = copy.deepcopy(usuario)

    def obtener(self, usuario_id: str) -> Optional[Usuario]:
        u = self._datos.get(usuario_id)
        return copy.deepcopy(u) if u else None

    def buscar_por_celular(self, celular: str) -> Optional[Usuario]:
        return next((copy.deepcopy(u) for u in self._datos.values() if u.celular == celular), None)

    def conductores_disponibles(self) -> List[Conductor]:
        return [copy.deepcopy(u) for u in self._datos.values()
                if isinstance(u, Conductor) and u.disponible]


class PedidosEnMemoria(RepositorioPedidos):
    def __init__(self) -> None:
        self._datos: Dict[str, Pedido] = {}

    def guardar(self, pedido: Pedido) -> None:
        self._datos[pedido.id] = copy.deepcopy(pedido)

    def obtener(self, pedido_id: str) -> Optional[Pedido]:
        p = self._datos.get(pedido_id)
        return copy.deepcopy(p) if p else None

    def activo_de_pasajero(self, pasajero_id: str) -> Optional[Pedido]:
        return next((copy.deepcopy(p) for p in self._datos.values()
                     if p.pasajero_id == pasajero_id and p.activo), None)

    def buscando_taxi(self) -> List[Pedido]:
        from ..dominio import EstadoPedido
        return [copy.deepcopy(p) for p in self._datos.values() if p.estado == EstadoPedido.BUSCANDO]

    def de_usuario(self, usuario_id: str) -> List[Pedido]:
        return [copy.deepcopy(p) for p in self._datos.values()
                if usuario_id in (p.pasajero_id, p.conductor_id)]
