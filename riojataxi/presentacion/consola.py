"""Capa de presentación de demostración: recorre un viaje completo en consola.

La app móvil (pantallas Android) está fuera de este incremento; esta consola
usa los mismos servicios que usaría la app, así que demuestra el flujo real.

Uso:  python -m riojataxi.presentacion.consola [ruta.db]
"""
from __future__ import annotations

import sys

from ..aplicacion import ServicioConductor, ServicioCuentas, ServicioPedidos
from ..dominio import ErrorDominio, Ubicacion
from ..infraestructura import PedidosSQLite, UsuariosSQLite, conectar

# Puntos de prueba en el centro de Chiclayo (coordenadas aproximadas, solo para la demo).
PLAZA_DE_ARMAS = Ubicacion(-6.77137, -79.84088)
CERCA_DE_LA_PLAZA = Ubicacion(-6.77380, -79.83950)     # unos 310 m
LEJOS = Ubicacion(-6.79000, -79.84500)                 # más de 2 km
DESTINO = Ubicacion(-6.76050, -79.86280)               # unos 2,7 km


def paso(texto: str) -> None:
    print(f"\n> {texto}")


def main(ruta_db: str = ":memory:") -> None:
    con = conectar(ruta_db)
    usuarios, pedidos = UsuariosSQLite(con), PedidosSQLite(con)
    cuentas = ServicioCuentas(usuarios)
    app_pasajero = ServicioPedidos(usuarios, pedidos)
    app_conductor = ServicioConductor(usuarios, pedidos)

    print("RIOJATAXI · demostración del núcleo (arquitectura en capas + POO)")

    paso("HU-01 / HU-02: registro de un pasajero y de dos conductores")
    ana = cuentas.registrar_pasajero("Ana Pasajera", "987654321", "ana@correo.pe", "clave-segura")
    luis = cuentas.registrar_conductor("Luis Conductor", "912345678", "luis@correo.pe", "clave-segura",
                                       "M1A-234", "Toyota Yaris", "amarillo")
    pepe = cuentas.registrar_conductor("Pepe Lejano", "923456789", "pepe@correo.pe", "clave-segura",
                                       "B2C-567", "Kia Rio", "amarillo")
    print(f"  pasajero: {ana.nombre} | conductores: {luis.nombre} ({luis.vehiculo.placa}), {pepe.nombre}")

    paso("HU-03: inicio de sesión")
    print(f"  sesión iniciada como {cuentas.iniciar_sesion('987654321', 'clave-segura').rol}")
    try:
        cuentas.iniciar_sesion("987654321", "otra-clave")
    except ErrorDominio as e:
        print(f"  clave incorrecta -> rechazado: {e}")

    paso("HU-15: los conductores se ponen disponibles")
    app_conductor.cambiar_disponibilidad(luis.id, True, CERCA_DE_LA_PLAZA)
    app_conductor.cambiar_disponibilidad(pepe.id, True, LEJOS)

    paso("HU-06: taxis libres a 400 m de la Plaza de Armas")
    for c in app_pasajero.taxis_cercanos(PLAZA_DE_ARMAS):
        print(f"  {c.nombre} a {c.ubicacion.distancia_a(PLAZA_DE_ARMAS):.0f} m")

    paso("HU-12: tarifa aproximada antes de confirmar")
    print(f"  S/ {app_pasajero.cotizar(PLAZA_DE_ARMAS, DESTINO):.2f} (aproximada)")

    paso("HU-05: Ana pide un taxi")
    pedido = app_pasajero.pedir_taxi(ana.id, PLAZA_DE_ARMAS, DESTINO)
    print(f"  pedido {pedido.id[:8]} -> estado: {pedido.estado.value}")
    try:
        app_pasajero.pedir_taxi(ana.id, PLAZA_DE_ARMAS, DESTINO)
    except ErrorDominio as e:
        print(f"  segundo pedido -> rechazado: {e}")

    paso("HU-08: ¿a quién le llega el pedido?")
    print(f"  {luis.nombre}: {len(app_conductor.pedidos_cercanos(luis.id))} pedido(s)")
    print(f"  {pepe.nombre}: {len(app_conductor.pedidos_cercanos(pepe.id))} pedido(s)")

    paso("HU-09 / HU-10: Luis acepta y ve dónde está Ana")
    app_conductor.aceptar(luis.id, pedido.id)
    ub = app_conductor.ubicacion_pasajero(luis.id, pedido.id)
    print(f"  pasajera en ({ub.latitud}, {ub.longitud})")

    paso("HU-13 / HU-11: Ana ve los datos del taxi y cuánto le falta")
    d = app_pasajero.datos_conductor(ana.id, pedido.id)
    print(f"  {d.nombre} · {d.modelo} {d.color} · placa {d.placa}")
    _, falta = app_pasajero.seguimiento(ana.id, pedido.id)
    print(f"  el taxi está a {falta:.0f} m")

    paso("HU-14: inicio y fin del viaje")
    app_conductor.iniciar_viaje(luis.id, pedido.id)
    final = app_conductor.finalizar_viaje(luis.id, pedido.id)
    print("  " + " -> ".join(e.value for e, _ in final.historial))

    paso("HU-16: historial de Ana")
    for p in app_conductor.historial(ana.id):
        print(f"  viaje {p.id[:8]} · S/ {p.tarifa_estimada:.2f} · {p.estado.value}")
    con.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ":memory:")
