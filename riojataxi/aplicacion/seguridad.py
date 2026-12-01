"""Hash de contraseñas con PBKDF2 (biblioteca estándar de Python).

Nunca se guarda la contraseña en texto plano.
"""
from __future__ import annotations

import hashlib
import hmac
import os

ITERACIONES = 120_000


def hashear(clave: str) -> str:
    sal = os.urandom(16)
    derivada = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, ITERACIONES)
    return f"{sal.hex()}${derivada.hex()}"


def verificar(clave: str, guardado: str) -> bool:
    sal_hex, derivada_hex = guardado.split("$")
    calculada = hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal_hex), ITERACIONES)
    return hmac.compare_digest(calculada.hex(), derivada_hex)
