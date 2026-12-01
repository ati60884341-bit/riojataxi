"""Entidades de usuario: Pasajero y Conductor heredan de Usuario."""
from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

from .errores import DatosInvalidos
from .ubicacion import Ubicacion

PATRON_CELULAR = re.compile(r"^9\d{8}$")          # celular peruano: 9 dígitos, empieza en 9
PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PATRON_PLACA = re.compile(r"^[A-Z0-9]{3}-?[0-9]{3}$")  # formato de placa peruana, p. ej. ABC-123


@dataclass
class Usuario(ABC):
    """Datos comunes a cualquier persona registrada en la app."""

    id: str
    nombre: str
    celular: str
    correo: str
    hash_clave: str = field(repr=False)

    def __post_init__(self) -> None:
        if not self.nombre or not self.nombre.strip():
            raise DatosInvalidos("El nombre es obligatorio.")
        if not PATRON_CELULAR.match(self.celular):
            raise DatosInvalidos("El celular debe tener 9 dígitos y empezar con 9.")
        if not PATRON_CORREO.match(self.correo):
            raise DatosInvalidos("El correo no tiene un formato válido.")

    @property
    @abstractmethod
    def rol(self) -> str:
        """Nombre del rol, usado para controlar permisos."""


@dataclass
class Pasajero(Usuario):
    @property
    def rol(self) -> str:
        return "pasajero"


@dataclass(frozen=True)
class Vehiculo:
    placa: str
    modelo: str
    color: str

    def __post_init__(self) -> None:
        if not PATRON_PLACA.match(self.placa.upper()):
            raise DatosInvalidos("La placa no tiene un formato válido (ejemplo: ABC-123).")
        if not self.modelo.strip() or not self.color.strip():
            raise DatosInvalidos("El modelo y el color del vehículo son obligatorios.")


@dataclass
class Conductor(Usuario):
    vehiculo: Optional[Vehiculo] = None
    disponible: bool = False
    ubicacion: Optional[Ubicacion] = None

    @property
    def rol(self) -> str:
        return "conductor"

    def ponerse_disponible(self, ubicacion: Ubicacion) -> None:
        if self.vehiculo is None:
            raise DatosInvalidos("Registra tu vehículo antes de recibir pedidos.")
        self.ubicacion = ubicacion
        self.disponible = True

    def ponerse_no_disponible(self) -> None:
        self.disponible = False

    def mover_a(self, ubicacion: Ubicacion) -> None:
        self.ubicacion = ubicacion
