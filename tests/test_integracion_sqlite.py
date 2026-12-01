"""Pruebas de integración: servicios reales con la base de datos SQLite."""
from riojataxi.aplicacion import ServicioConductor, ServicioCuentas, ServicioPedidos
from riojataxi.dominio import EstadoPedido
from riojataxi.infraestructura import PedidosSQLite, UsuariosSQLite, conectar

import pytest

from .conftest import A_310_M, CLAVE, DESTINO, PLAZA


@pytest.fixture
def abrir():
    """Abre conexiones a la base y las cierra todas al terminar la prueba."""
    abiertas = []

    def _servicios(ruta):
        con = conectar(str(ruta))
        abiertas.append(con)
        u, p = UsuariosSQLite(con), PedidosSQLite(con)
        return ServicioCuentas(u), ServicioPedidos(u, p), ServicioConductor(u, p), u, p

    yield _servicios
    for con in abiertas:
        con.close()


def test_cp28_el_pedido_y_su_historial_sobreviven_al_reabrir_la_base(tmp_path, abrir):
    """CP-28 · integración: lo guardado se recupera igual tras cerrar y abrir la conexión."""
    ruta = tmp_path / "rt.db"
    cuentas, pasajero_app, conductor_app, *_ = abrir(ruta)
    ana = cuentas.registrar_pasajero("Ana", "987654321", "ana@correo.pe", CLAVE)
    luis = cuentas.registrar_conductor("Luis", "912345678", "luis@correo.pe", CLAVE,
                                       "M1A-234", "Toyota Yaris", "amarillo")
    conductor_app.cambiar_disponibilidad(luis.id, True, A_310_M)
    pedido = pasajero_app.pedir_taxi(ana.id, PLAZA, DESTINO)
    conductor_app.aceptar(luis.id, pedido.id)

    *_, usuarios, pedidos = abrir(ruta)          # conexión nueva al mismo archivo
    recuperado = pedidos.obtener(pedido.id)
    assert recuperado.estado == EstadoPedido.ACEPTADO
    assert [e for e, _ in recuperado.historial] == [EstadoPedido.BUSCANDO, EstadoPedido.ACEPTADO]
    assert usuarios.obtener(luis.id).vehiculo.placa == "M1A-234"


def test_cp29_flujo_completo_de_un_viaje(tmp_path, abrir):
    """CP-29 · sistema: registro, pedido, aceptación, viaje e historial con SQLite."""
    cuentas, pasajero_app, conductor_app, *_ = abrir(tmp_path / "rt.db")
    ana = cuentas.registrar_pasajero("Ana", "987654321", "ana@correo.pe", CLAVE)
    luis = cuentas.registrar_conductor("Luis", "912345678", "luis@correo.pe", CLAVE,
                                       "M1A-234", "Toyota Yaris", "amarillo")
    conductor_app.cambiar_disponibilidad(luis.id, True, A_310_M)
    pedido = pasajero_app.pedir_taxi(ana.id, PLAZA, DESTINO)
    assert [p.id for p in conductor_app.pedidos_cercanos(luis.id)] == [pedido.id]
    conductor_app.aceptar(luis.id, pedido.id)
    conductor_app.iniciar_viaje(luis.id, pedido.id)
    conductor_app.finalizar_viaje(luis.id, pedido.id)
    historial = conductor_app.historial(ana.id)
    assert len(historial) == 1 and historial[0].estado == EstadoPedido.FINALIZADO


def test_cp33_la_demo_de_consola_recorre_un_viaje_completo(capsys):
    """CP-33 · sistema: la demo usa los servicios reales y termina con el historial."""
    from riojataxi.presentacion.consola import main
    main(":memory:")
    salida = capsys.readouterr().out
    assert "Buscando taxi -> Aceptado -> En curso -> Finalizado" in salida
