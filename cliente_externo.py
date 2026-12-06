"""
cliente_externo.py - Cliente HTTP externo que ejecuta la tabla de casos.

Usa ``httpx2`` contra un servidor en ejecución (por defecto
``http://127.0.0.1:8000``). Realiza un health check previo y luego ejecuta todos
los ``CASOS`` de ``casos.py``.
"""

from __future__ import annotations

import sys

import httpx2

from casos import CASOS, ejecutar_caso


def main(base_url: str) -> bool:
    """Health check + ejecución de casos. Devuelve True si todos pasan."""
    with httpx2.Client(base_url=base_url, timeout=5) as cliente:
        salud = cliente.get("/salud")

    if salud.status_code != 200:
        print(f"Health check falló: GET /salud -> {salud.status_code}")
        return False

    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado_obtenido, _ = ejecutar_caso(cliente, caso)
            if ok:
                cumplidos += 1
            print(
                f"{'PASA' if ok else 'FALLA'}  {caso['id']} {caso['metodo']} "
                f"{caso['ruta']} esperado={caso['estado']} obtenido={estado_obtenido}"
            )

    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        resultado = main(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    sys.exit(0 if resultado else 1)
