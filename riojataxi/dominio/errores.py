"""Errores del dominio de RIOJATAXI.

Cada regla de negocio que se rompe lanza un error con nombre propio, para
que las capas superiores sepan qué mensaje mostrar sin revisar textos.
"""


class ErrorDominio(Exception):
    """Base de todos los errores de negocio."""


class DatosInvalidos(ErrorDominio):
    """Un dato obligatorio falta o tiene un formato incorrecto."""


class TransicionInvalida(ErrorDominio):
    """Se intentó pasar un pedido a un estado que no está permitido."""


class NoAutorizado(ErrorDominio):
    """El usuario no tiene permiso para la operación."""


class NoEncontrado(ErrorDominio):
    """El registro buscado no existe."""


class OperacionNoPermitida(ErrorDominio):
    """La operación choca con una regla de negocio (por ejemplo, un pedido activo)."""
