# RIOJATAXI · núcleo en capas con POO

Núcleo de una app para pedir taxi por cercanía en Chiclayo: el pasajero pide un
taxi desde su ubicación, le llega a los conductores libres a 400 m o menos, ve
la tarifa aproximada antes de confirmar y sigue el viaje hasta el final.

Proyecto del informe final individual de **Metodologías de Desarrollo de Software**
(I.E.S. República Federal de Alemania, Chiclayo, 2026-II).
Autor: **Rioja Santisteban Alejandro** · Docente: Dr. Robin Falen Larrea.

## Qué está implementado y qué no

| Parte | Estado |
|---|---|
| Dominio, casos de uso y persistencia SQLite (HU-01 a HU-18) | Implementado y probado |
| Demostración en consola que recorre un viaje completo | Implementado |
| Pantallas de la app móvil (Android) y mapa visual | Pendiente (siguiente incremento) |
| GPS real del celular | Simulado con coordenadas de prueba |
| Pago en línea, calificaciones, botón de emergencia, panel de administración | Fuera del alcance de esta versión |

## Arquitectura

```
presentacion/      demo de consola (en el futuro, la app móvil)
      │ usa
aplicacion/        casos de uso: ServicioCuentas, ServicioPedidos, ServicioConductor
      │ usa                         ▲ implementa los puertos
dominio/           entidades y reglas  infraestructura/  repositorios en memoria y SQLite
```

Las dependencias apuntan hacia el dominio. La capa de aplicación depende de
interfaces (`puertos.py`), no de SQLite, así que las pruebas usan repositorios
en memoria y la demo usa la base de datos sin cambiar ningún servicio.

## Cómo ejecutarlo

Requiere Python 3.10 o superior. No usa librerías externas en tiempo de ejecución.

```bash
pip install -r requirements-dev.txt
python -m pytest -v --cov=riojataxi      # 33 pruebas
python -m riojataxi.presentacion.consola  # demostración de un viaje completo
```

## Integración continua

Cada `push` y cada pull request ejecuta `.github/workflows/ci.yml`: corre las
pruebas en Python 3.11, 3.12 y 3.13, exige al menos 90 % de cobertura y, si todo
pasa en la rama `main`, empaqueta el núcleo como artefacto descargable.
