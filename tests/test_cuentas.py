"""Pruebas de cuentas y seguridad: HU-01, HU-02, HU-03 y HU-18."""
import pytest

from riojataxi.dominio import DatosInvalidos, NoAutorizado, OperacionNoPermitida

from .conftest import CLAVE


def test_cp01_registro_de_pasajero_con_datos_validos(env):
    """CP-01 · HU-01: se crea la cuenta con rol pasajero."""
    p = env.pasajero()
    assert p.rol == "pasajero"
    assert env.usuarios.buscar_por_celular("987654321").id == p.id


def test_cp02_registro_con_celular_invalido(env):
    """CP-02 · HU-01: el celular debe tener 9 dígitos y empezar con 9."""
    with pytest.raises(DatosInvalidos, match="celular"):
        env.cuentas.registrar_pasajero("Ana", "12345", "ana@correo.pe", CLAVE)


def test_cp03_registro_con_celular_repetido(env):
    """CP-03 · HU-01: no se permiten dos cuentas con el mismo celular."""
    env.pasajero()
    with pytest.raises(OperacionNoPermitida):
        env.pasajero()


def test_cp04_contrasena_demasiado_corta(env):
    """CP-04 · HU-01: la contraseña necesita al menos 8 caracteres."""
    with pytest.raises(DatosInvalidos, match="8 caracteres"):
        env.cuentas.registrar_pasajero("Ana", "987654321", "ana@correo.pe", "1234")


def test_cp05_conductor_con_placa_invalida(env):
    """CP-05 · HU-02: la placa debe tener el formato ABC-123."""
    with pytest.raises(DatosInvalidos, match="placa"):
        env.cuentas.registrar_conductor("Luis", "912345678", "luis@correo.pe", CLAVE,
                                        "XX", "Toyota Yaris", "amarillo")


def test_cp06_inicio_de_sesion_correcto(env):
    """CP-06 · HU-03: con celular y clave correctos se obtiene el usuario."""
    p = env.pasajero()
    assert env.cuentas.iniciar_sesion("987654321", CLAVE).id == p.id


def test_cp07_inicio_de_sesion_con_clave_incorrecta(env):
    """CP-07 · HU-03: clave incorrecta se rechaza con un mensaje que no revela qué falló."""
    env.pasajero()
    with pytest.raises(NoAutorizado, match="Celular o contraseña incorrectos"):
        env.cuentas.iniciar_sesion("987654321", "otra-clave")


def test_cp08_la_clave_no_se_guarda_en_texto_plano(env):
    """CP-08 · HU-18: solo se guarda el hash con sal."""
    p = env.pasajero()
    guardado = env.usuarios.obtener(p.id).hash_clave
    assert CLAVE not in guardado and "$" in guardado
