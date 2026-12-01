"""Pruebas del flujo del conductor: HU-08, HU-09, HU-10, HU-14, HU-15, HU-16 y HU-17."""
import pytest

from riojataxi.dominio import EstadoPedido, NoAutorizado

from .conftest import A_2_KM, DESTINO, PLAZA


def test_cp15_conductor_disponible_recibe_pedido_cercano(env):
    """CP-15 · HU-08: a 400 m o menos, el pedido le llega."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    assert [x.id for x in env.conductor_app.pedidos_cercanos(c.id)] == [pedido.id]


def test_cp16_conductor_lejano_no_recibe_el_pedido(env):
    """CP-16 · HU-08: a más de 400 m, el pedido no le llega."""
    p, c = env.pasajero(), env.conductor(en=A_2_KM)
    env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    assert env.conductor_app.pedidos_cercanos(c.id) == []


def test_cp17_conductor_no_disponible_no_recibe_pedidos(env):
    """CP-17 · HU-15: quien se pone 'no disponible' deja de recibir pedidos."""
    p, c = env.pasajero(), env.conductor()
    env.conductor_app.cambiar_disponibilidad(c.id, False)
    env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    assert env.conductor_app.pedidos_cercanos(c.id) == []


def test_cp18_aceptar_un_pedido(env):
    """CP-18 · HU-09: el pedido pasa a 'Aceptado' y el conductor queda ocupado."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    aceptado = env.conductor_app.aceptar(c.id, pedido.id)
    assert aceptado.estado == EstadoPedido.ACEPTADO and aceptado.conductor_id == c.id
    assert not env.usuarios.obtener(c.id).disponible


def test_cp19_rechazar_un_pedido(env):
    """CP-19 · HU-09: el pedido rechazado no se le vuelve a mostrar a ese conductor."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    env.conductor_app.rechazar(c.id, pedido.id)
    assert env.conductor_app.pedidos_cercanos(c.id) == []


def test_cp20_solo_el_conductor_asignado_ve_al_pasajero(env):
    """CP-20 · HU-10: otro conductor no puede ver la ubicación del pasajero."""
    p = env.pasajero()
    c1 = env.conductor("912345678", "M1A-234")
    c2 = env.conductor("923456789", "B2C-567")
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    env.conductor_app.aceptar(c1.id, pedido.id)
    assert env.conductor_app.ubicacion_pasajero(c1.id, pedido.id) == PLAZA
    with pytest.raises(NoAutorizado):
        env.conductor_app.ubicacion_pasajero(c2.id, pedido.id)


def test_cp25_inicio_y_fin_del_viaje(env):
    """CP-25 · HU-14: el historial guarda los cuatro estados en orden y el conductor queda libre."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    env.conductor_app.aceptar(c.id, pedido.id)
    env.conductor_app.iniciar_viaje(c.id, pedido.id)
    final = env.conductor_app.finalizar_viaje(c.id, pedido.id)
    assert [e for e, _ in final.historial] == [EstadoPedido.BUSCANDO, EstadoPedido.ACEPTADO,
                                               EstadoPedido.EN_CURSO, EstadoPedido.FINALIZADO]
    assert env.usuarios.obtener(c.id).disponible


def test_cp26_historial_de_pasajero_y_conductor(env):
    """CP-26 · HU-16 y HU-17: ambos ven el viaje terminado; los activos no aparecen."""
    p, c = env.pasajero(), env.conductor()
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    assert env.conductor_app.historial(p.id) == []
    env.conductor_app.aceptar(c.id, pedido.id)
    env.conductor_app.iniciar_viaje(c.id, pedido.id)
    env.conductor_app.finalizar_viaje(c.id, pedido.id)
    assert [x.id for x in env.conductor_app.historial(p.id)] == [pedido.id]
    assert [x.id for x in env.conductor_app.historial(c.id)] == [pedido.id]


def test_cp32_conductor_lejano_no_puede_aceptar_el_pedido(env):
    """CP-32 · HU-08: aunque conozca el código del pedido, un conductor a más de 400 m no puede aceptarlo."""
    from riojataxi.dominio import OperacionNoPermitida
    p, lejano = env.pasajero(), env.conductor(en=A_2_KM)
    pedido = env.pasajero_app.pedir_taxi(p.id, PLAZA, DESTINO)
    with pytest.raises(OperacionNoPermitida, match="400 m"):
        env.conductor_app.aceptar(lejano.id, pedido.id)
    assert env.pedidos.obtener(pedido.id).estado == EstadoPedido.BUSCANDO
