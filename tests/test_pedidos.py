"""Pruebas del flujo del pasajero: HU-05, HU-06, HU-07, HU-11, HU-12, HU-13 y HU-18."""
import pytest

from riojataxi.dominio import (CalculadoraTarifa, DatosInvalidos, EstadoPedido, NoAutorizado,
                               OperacionNoPermitida, TransicionInvalida, Ubicacion)

from .conftest import A_2_KM, A_310_M, DESTINO, PLAZA


def test_cp09_pedir_taxi_con_gps_activo(env):
    """CP-09 · HU-05: el pedido sale con la ubicación y el estado 'Buscando taxi'."""
    p = env.pasajero()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    assert pedido.estado == EstadoPedido.BUSCANDO
    assert pedido.origen == PLAZA


def test_cp10_pedir_taxi_con_gps_apagado(env):
    """CP-10 · HU-05: sin ubicación la app pide encender el GPS."""
    p = env.pasajero()
    with pytest.raises(DatosInvalidos, match="GPS"):
        env.pasajero_app.pedir_taxi(p.id, None, DESTINO)


def test_cp11_no_se_permite_un_segundo_pedido_activo(env):
    """CP-11 · HU-05: con un pedido activo no se puede pedir otro."""
    p = env.pasajero()
    env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    with pytest.raises(OperacionNoPermitida, match="pedido activo"):
        env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)


def test_cp12_taxis_cercanos_solo_hasta_400_m(env):
    """CP-12 · HU-06: aparecen los taxis a 400 m o menos, del más cercano al más lejano."""
    cerca = env.conductor("912345678", "M1A-234", en=A_310_M)
    env.conductor("923456789", "B2C-567", en=A_2_KM)
    encima = env.conductor("934567890", "C3D-890", en=Ubicacion(-6.77150, -79.84090))
    ids = [c.id for c in env.pasajero_app.taxis_cercanos(PLAZA)]
    assert ids == [encima.id, cerca.id]


def test_cp13_cancelar_antes_de_que_llegue_el_taxi(env):
    """CP-13 · HU-07: un pedido que busca taxi se puede cancelar."""
    p = env.pasajero()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    assert env.pasajero_app.cancelar(p.id, pedido.id).estado == EstadoPedido.CANCELADO


def test_cp14_no_se_cancela_un_viaje_en_curso(env):
    """CP-14 · HU-07: con el viaje en curso, la cancelación se rechaza y el estado se conserva."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    env.conductor_app.aceptar(c.id, pedido.id)
    env.conductor_app.iniciar_viaje(c.id, pedido.id)
    with pytest.raises(TransicionInvalida):
        env.pasajero_app.cancelar(p.id, pedido.id)
    assert env.pedidos.obtener(pedido.id).estado == EstadoPedido.EN_CURSO


def test_cp21_seguimiento_del_taxi(env):
    """CP-21 · HU-11: el pasajero ve cuánto le falta al taxi y se actualiza al moverse."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    env.conductor_app.aceptar(c.id, pedido.id)
    _, antes = env.pasajero_app.seguimiento(p.id, pedido.id)
    env.conductor_app.actualizar_posicion(c.id, Ubicacion(-6.77200, -79.84050))
    _, despues = env.pasajero_app.seguimiento(p.id, pedido.id)
    assert 250 < antes < 400 and despues < antes


def test_cp22_tarifa_minima_y_redondeo():
    """CP-22 · HU-12: un viaje muy corto cobra la mínima; el monto se redondea a S/ 0,50."""
    t = CalculadoraTarifa()
    assert t.estimar(PLAZA, PLAZA) == 5.00
    monto = t.estimar(PLAZA, DESTINO)
    assert monto * 2 == int(monto * 2)


def test_cp23_la_tarifa_se_recalcula_si_cambia_el_destino(env):
    """CP-23 · HU-12: un destino más lejano da una tarifa mayor."""
    cerca = env.pasajero_app.cotizar(PLAZA, A_310_M)
    lejos = env.pasajero_app.cotizar(PLAZA, DESTINO)
    assert lejos > cerca


def test_cp24_datos_del_conductor_asignado(env):
    """CP-24 · HU-13: el pasajero ve nombre, placa, modelo y color."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    env.conductor_app.aceptar(c.id, pedido.id)
    d = env.pasajero_app.datos_conductor(p.id, pedido.id)
    assert (d.nombre, d.placa, d.color) == ("Luis", "M1A-234", "amarillo")


def test_cp27_no_se_ve_el_pedido_de_otra_persona(env):
    """CP-27 · HU-18: un pasajero no puede consultar el pedido de otro."""
    ana = env.pasajero("987654321")
    beto = env.pasajero("976543210")
    pedido = env.pasajero_app.pedir_taxi(ana.id, PLAZA, DESTINO)
    with pytest.raises(NoAutorizado):
        env.pasajero_app.seguimiento(beto.id, pedido.id)


def test_cp30_ubicacion_fuera_de_rango():
    """CP-30 · HU-04: una latitud imposible se rechaza."""
    with pytest.raises(DatosInvalidos, match="latitud"):
        Ubicacion(120, -79.84)


def test_cp31_distancia_conocida():
    """CP-31 · HU-06: Haversine da unos 111 km por grado de latitud."""
    km = Ubicacion(0, 0).distancia_a(Ubicacion(1, 0)) / 1000
    assert 111.0 < km < 111.4
