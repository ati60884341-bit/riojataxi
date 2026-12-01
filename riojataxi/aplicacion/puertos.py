"""Puertos (interfaces) que la capa de aplicación necesita de la infraestructura.

Los servicios dependen de estas clases abstractas y no de SQLite ni de la
memoria: así se cumple la inversión de dependencias y las pruebas pueden
usar repositorios en memoria.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from ..dominio import Conductor, Pedido, Usuario


class RepositorioUsuarios(ABC):
    @abstractmethod
    def guardar(self, usuario: Usuario) -> None: ...

    @abstractmethod
    def obtener(self, usuario_id: str) -> Optional[Usuario]: ...

    @abstractmethod
    def buscar_por_celular(self, celular: str) -> Optional[Usuario]: ...

    @abstractmethod
    def conductores_disponibles(self) -> List[Conductor]: ...


class RepositorioPedidos(ABC):
    @abstractmethod
    def guardar(self, pedido: Pedido) -> None: ...

    @abstractmethod
    def obtener(self, pedido_id: str) -> Optional[Pedido]: ...

    @abstractmethod
    def activo_de_pasajero(self, pasajero_id: str) -> Optional[Pedido]: ...

    @abstractmethod
    def buscando_taxi(self) -> List[Pedido]: ...

    @abstractmethod
    def de_usuario(self, usuario_id: str) -> List[Pedido]: ...
