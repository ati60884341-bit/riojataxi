"""Repositorios con SQLite: guardan los datos en un archivo .db.

Implementan los mismos puertos que los repositorios en memoria, así que los
servicios no cambian al pasar de uno a otro.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import List, Optional

from ..aplicacion.puertos import RepositorioPedidos, RepositorioUsuarios
from ..dominio import Conductor, EstadoPedido, Pasajero, Pedido, Ubicacion, Usuario, Vehiculo

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id TEXT PRIMARY KEY,
    rol TEXT NOT NULL CHECK (rol IN ('pasajero', 'conductor')),
    nombre TEXT NOT NULL,
    celular TEXT NOT NULL UNIQUE,
    correo TEXT NOT NULL,
    hash_clave TEXT NOT NULL,
    placa TEXT UNIQUE, modelo TEXT, color TEXT,
    disponible INTEGER NOT NULL DEFAULT 0,
    lat REAL, lon REAL
);
CREATE TABLE IF NOT EXISTS pedidos (
    id TEXT PRIMARY KEY,
    pasajero_id TEXT NOT NULL REFERENCES usuarios(id),
    conductor_id TEXT REFERENCES usuarios(id),
    origen_lat REAL NOT NULL, origen_lon REAL NOT NULL,
    destino_lat REAL NOT NULL, destino_lon REAL NOT NULL,
    tarifa_estimada REAL NOT NULL CHECK (tarifa_estimada > 0),
    estado TEXT NOT NULL,
    rechazado_por TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS historial_estados (
    pedido_id TEXT NOT NULL REFERENCES pedidos(id),
    orden INTEGER NOT NULL,
    estado TEXT NOT NULL,
    fecha TEXT NOT NULL,
    PRIMARY KEY (pedido_id, orden)
);
"""


class BaseSQLite:
    def __init__(self, conexion: sqlite3.Connection) -> None:
        self._db = conexion
        self._db.row_factory = sqlite3.Row
        self._db.executescript(ESQUEMA)


def conectar(ruta: str = "riojataxi.db") -> sqlite3.Connection:
    con = sqlite3.connect(ruta)
    con.execute("PRAGMA foreign_keys = ON")
    return con


class UsuariosSQLite(BaseSQLite, RepositorioUsuarios):
    def guardar(self, u: Usuario) -> None:
        v = getattr(u, "vehiculo", None)
        ub = getattr(u, "ubicacion", None)
        self._db.execute(
            "INSERT OR REPLACE INTO usuarios VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (u.id, u.rol, u.nombre, u.celular, u.correo, u.hash_clave,
             v.placa if v else None, v.modelo if v else None, v.color if v else None,
             int(getattr(u, "disponible", False)),
             ub.latitud if ub else None, ub.longitud if ub else None))
        self._db.commit()

    def _armar(self, f: sqlite3.Row) -> Usuario:
        if f["rol"] == "pasajero":
            return Pasajero(f["id"], f["nombre"], f["celular"], f["correo"], f["hash_clave"])
        vehiculo = Vehiculo(f["placa"], f["modelo"], f["color"]) if f["placa"] else None
        ubicacion = Ubicacion(f["lat"], f["lon"]) if f["lat"] is not None else None
        return Conductor(f["id"], f["nombre"], f["celular"], f["correo"], f["hash_clave"],
                         vehiculo=vehiculo, disponible=bool(f["disponible"]), ubicacion=ubicacion)

    def obtener(self, usuario_id: str) -> Optional[Usuario]:
        f = self._db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return self._armar(f) if f else None

    def buscar_por_celular(self, celular: str) -> Optional[Usuario]:
        f = self._db.execute("SELECT * FROM usuarios WHERE celular = ?", (celular,)).fetchone()
        return self._armar(f) if f else None

    def conductores_disponibles(self) -> List[Conductor]:
        filas = self._db.execute("SELECT * FROM usuarios WHERE rol = 'conductor' AND disponible = 1")
        return [self._armar(f) for f in filas]


class PedidosSQLite(BaseSQLite, RepositorioPedidos):
    def guardar(self, p: Pedido) -> None:
        self._db.execute(
            "INSERT OR REPLACE INTO pedidos VALUES (?,?,?,?,?,?,?,?,?,?)",
            (p.id, p.pasajero_id, p.conductor_id, p.origen.latitud, p.origen.longitud,
             p.destino.latitud, p.destino.longitud, p.tarifa_estimada, p.estado.name,
             ",".join(sorted(p.rechazado_por))))
        self._db.execute("DELETE FROM historial_estados WHERE pedido_id = ?", (p.id,))
        self._db.executemany(
            "INSERT INTO historial_estados VALUES (?,?,?,?)",
            [(p.id, i, estado.name, fecha.isoformat()) for i, (estado, fecha) in enumerate(p.historial)])
        self._db.commit()

    def _armar(self, f: sqlite3.Row) -> Pedido:
        historial = [(EstadoPedido[h["estado"]], datetime.fromisoformat(h["fecha"])) for h in self._db.execute(
            "SELECT estado, fecha FROM historial_estados WHERE pedido_id = ? ORDER BY orden", (f["id"],))]
        return Pedido(f["id"], f["pasajero_id"], Ubicacion(f["origen_lat"], f["origen_lon"]),
                      Ubicacion(f["destino_lat"], f["destino_lon"]), f["tarifa_estimada"],
                      estado=EstadoPedido[f["estado"]], conductor_id=f["conductor_id"],
                      rechazado_por=set(filter(None, f["rechazado_por"].split(","))),
                      historial=historial)

    def _uno(self, sql: str, *args) -> Optional[Pedido]:
        f = self._db.execute(sql, args).fetchone()
        return self._armar(f) if f else None

    def obtener(self, pedido_id: str) -> Optional[Pedido]:
        return self._uno("SELECT * FROM pedidos WHERE id = ?", pedido_id)

    def activo_de_pasajero(self, pasajero_id: str) -> Optional[Pedido]:
        return self._uno("SELECT * FROM pedidos WHERE pasajero_id = ? AND estado IN ('BUSCANDO','ACEPTADO','EN_CURSO')",
                         pasajero_id)

    def buscando_taxi(self) -> List[Pedido]:
        return [self._armar(f) for f in self._db.execute("SELECT * FROM pedidos WHERE estado = 'BUSCANDO'")]

    def de_usuario(self, usuario_id: str) -> List[Pedido]:
        return [self._armar(f) for f in self._db.execute(
            "SELECT * FROM pedidos WHERE pasajero_id = ? OR conductor_id = ?", (usuario_id, usuario_id))]
