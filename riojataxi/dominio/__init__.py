"""Capa de dominio: entidades y reglas de negocio puras, sin acceso a datos ni pantallas."""
from .errores import (DatosInvalidos, ErrorDominio, NoAutorizado, NoEncontrado,
                      OperacionNoPermitida, TransicionInvalida)
from .pedido import EstadoPedido, Pedido
from .tarifa import CalculadoraTarifa
from .ubicacion import Ubicacion
from .usuarios import Conductor, Pasajero, Usuario, Vehiculo

__all__ = [
    "Ubicacion", "Usuario", "Pasajero", "Conductor", "Vehiculo", "Pedido", "EstadoPedido",
    "CalculadoraTarifa", "ErrorDominio", "DatosInvalidos", "TransicionInvalida",
    "NoAutorizado", "NoEncontrado", "OperacionNoPermitida",
]
