"""Casos de uso de cuentas: HU-01, HU-02 y HU-03."""
from __future__ import annotations

import uuid

from ..dominio import Conductor, DatosInvalidos, NoAutorizado, OperacionNoPermitida, Pasajero, Usuario, Vehiculo
from . import seguridad
from .puertos import RepositorioUsuarios

LARGO_MINIMO_CLAVE = 8


class ServicioCuentas:
    def __init__(self, usuarios: RepositorioUsuarios) -> None:
        self._usuarios = usuarios

    def _validar_registro(self, celular: str, clave: str) -> None:
        if len(clave) < LARGO_MINIMO_CLAVE:
            raise DatosInvalidos(f"La contraseña debe tener al menos {LARGO_MINIMO_CLAVE} caracteres.")
        if self._usuarios.buscar_por_celular(celular):
            raise OperacionNoPermitida("Ya existe una cuenta con ese celular.")

    def registrar_pasajero(self, nombre: str, celular: str, correo: str, clave: str) -> Pasajero:
        self._validar_registro(celular, clave)
        pasajero = Pasajero(str(uuid.uuid4()), nombre, celular, correo, seguridad.hashear(clave))
        self._usuarios.guardar(pasajero)
        return pasajero

    def registrar_conductor(self, nombre: str, celular: str, correo: str, clave: str,
                            placa: str, modelo: str, color: str) -> Conductor:
        self._validar_registro(celular, clave)
        vehiculo = Vehiculo(placa.upper(), modelo, color)
        conductor = Conductor(str(uuid.uuid4()), nombre, celular, correo,
                              seguridad.hashear(clave), vehiculo=vehiculo)
        self._usuarios.guardar(conductor)
        return conductor

    def iniciar_sesion(self, celular: str, clave: str) -> Usuario:
        usuario = self._usuarios.buscar_por_celular(celular)
        # El mismo mensaje para celular o clave incorrectos: no revela cuál falló.
        if usuario is None or not seguridad.verificar(clave, usuario.hash_clave):
            raise NoAutorizado("Celular o contraseña incorrectos.")
        return usuario
