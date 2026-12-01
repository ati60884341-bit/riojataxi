import pytest

from riojataxi.aplicacion import ServicioConductor, ServicioCuentas, ServicioPedidos
from riojataxi.dominio import Ubicacion
from riojataxi.infraestructura import PedidosEnMemoria, UsuariosEnMemoria

PLAZA = Ubicacion(-6.77137, -79.84088)
A_310_M = Ubicacion(-6.77380, -79.83950)
A_2_KM = Ubicacion(-6.79000, -79.84500)
DESTINO = Ubicacion(-6.76050, -79.86280)
CLAVE = "clave-segura"


class Entorno:
    """Servicios conectados a repositorios en memoria, nuevos para cada prueba."""

    def __init__(self):
        self.usuarios = UsuariosEnMemoria()
        self.pedidos = PedidosEnMemoria()
        self.cuentas = ServicioCuentas(self.usuarios)
        self.pasajero_app = ServicioPedidos(self.usuarios, self.pedidos)
        self.conductor_app = ServicioConductor(self.usuarios, self.pedidos)

    def pasajero(self, celular="987654321"):
        return self.cuentas.registrar_pasajero("Ana", celular, "ana@correo.pe", CLAVE)

    def conductor(self, celular="912345678", placa="M1A-234", en=A_310_M, disponible=True):
        c = self.cuentas.registrar_conductor("Luis", celular, "luis@correo.pe", CLAVE,
                                             placa, "Toyota Yaris", "amarillo")
        if disponible:
            self.conductor_app.cambiar_disponibilidad(c.id, True, en)
        return c


@pytest.fixture
def env():
    return Entorno()
