"""Capa de infraestructura: persistencia en memoria y en SQLite."""
from .memoria import PedidosEnMemoria, UsuariosEnMemoria
from .sqlite import PedidosSQLite, UsuariosSQLite, conectar

__all__ = ["UsuariosEnMemoria", "PedidosEnMemoria", "UsuariosSQLite", "PedidosSQLite", "conectar"]
