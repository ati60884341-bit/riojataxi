"""Uso: python -m scripts.medir_rendimiento

Mide cuánto tarda la búsqueda de taxis cercanos (RNF-02) con 1000 conductores en SQLite."""
import random
import statistics
import time

import riojataxi.aplicacion.seguridad as seguridad
from riojataxi.aplicacion import ServicioCuentas, ServicioPedidos
from riojataxi.dominio import Ubicacion
from riojataxi.infraestructura import PedidosSQLite, UsuariosSQLite, conectar

seguridad.ITERACIONES = 1_000   # solo acelera la carga de datos de prueba; no afecta la búsqueda medida
random.seed(1)
con = conectar(":memory:")
usuarios, pedidos = UsuariosSQLite(con), PedidosSQLite(con)
cuentas, app = ServicioCuentas(usuarios), ServicioPedidos(usuarios, pedidos)
for i in range(1000):
    placa = f"{chr(65 + i % 26)}{chr(65 + (i // 26) % 26)}{i % 10}-{i % 1000:03d}"
    c = cuentas.registrar_conductor(f"Conductor {i}", f"9{i:08d}", f"c{i}@prueba.pe", "clave-segura",
                                    placa, "Kia Rio", "amarillo")
    c.ponerse_disponible(Ubicacion(-6.77 + random.uniform(-0.05, 0.05), -79.84 + random.uniform(-0.05, 0.05)))
    usuarios.guardar(c)
tiempos = []
for _ in range(20):
    inicio = time.perf_counter()
    cercanos = app.taxis_cercanos(Ubicacion(-6.77137, -79.84088))
    tiempos.append(time.perf_counter() - inicio)
print(f"conductores: 1000 | encontrados a 400 m: {len(cercanos)} | repeticiones: 20")
print(f"mediana: {statistics.median(tiempos) * 1000:.1f} ms | máximo: {max(tiempos) * 1000:.1f} ms")
con.close()
