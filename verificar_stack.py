"""
verificar_stack.py - Verificación de la composición de servicios (api + interfaz).

Ejecuta 7 comprobaciones (STK-1 a STK-7) con ``docker compose`` y ``httpx``.
"""

from __future__ import annotations

import json
import subprocess
import sys

import httpx

from casos import CASOS, ejecutar_caso

API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"


def compose(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", "compose", *args], capture_output=True, text=True)


def stk3_servicios_sanos() -> bool:
    r = compose("ps", "--format", "json")
    if r.returncode != 0:
        return False
    filas = []
    for linea in r.stdout.splitlines():
        linea = linea.strip()
        if linea:
            try:
                filas.append(json.loads(linea))
            except json.JSONDecodeError:
                continue
    return bool(filas) and all(fila.get("Health") == "healthy" for fila in filas)


def stk4_api_salud() -> bool:
    try:
        r = httpx.get(f"{API}/salud", timeout=5)
        return r.status_code == 200
    except Exception:
        return False


def stk5_interfaz_preguntar() -> bool:
    try:
        r = httpx.get(
            f"{INTERFAZ}/preguntar",
            params={"texto": "Cual es el plazo para devolver un producto?"},
            timeout=10,
        )
        return r.status_code == 200 and "fuentes" in r.json()
    except Exception:
        return False


def stk6_casos() -> tuple[bool, str]:
    try:
        with httpx.Client(base_url=API, timeout=10) as cliente:
            cumplidos = sum(1 for caso in CASOS if ejecutar_caso(cliente, caso)[0])
        return cumplidos == len(CASOS), f"{cumplidos}/{len(CASOS)}"
    except Exception:
        return False, "0/0"


def main() -> int:
    resultados: list[tuple[str, bool]] = []

    def registrar(nombre: str, ok: bool, extra: str = "") -> None:
        resultados.append((nombre, ok))
        print(f"{'PASA ' if ok else 'FALLA'} {nombre} {extra}")

    # STK-1: compose config válido
    r = compose("config", "--quiet")
    registrar("STK-1 compose config valido", r.returncode == 0)
    if r.returncode != 0:
        print("STK-1 falló; se detiene.")
        return 1

    # STK-2: levantar el stack
    r = compose("up", "-d", "--build", "--wait", "--wait-timeout", "120")
    registrar("STK-2 compose up", r.returncode == 0)
    if r.returncode != 0:
        compose("down")
        print("STK-2 falló; se detiene.")
        return 1

    try:
        registrar("STK-3 servicios healthy", stk3_servicios_sanos())
        registrar("STK-4 api /salud 200", stk4_api_salud())
        registrar("STK-5 interfaz /preguntar con fuentes", stk5_interfaz_preguntar())
        ok6, detalle6 = stk6_casos()
        registrar("STK-6 tabla de casos", ok6, detalle6)
    finally:
        compose("down")

    # STK-7: sin contenedores tras down
    r = compose("ps", "-q")
    registrar("STK-7 down sin contenedores", r.stdout.strip() == "")

    cumplidas = sum(1 for _, ok in resultados if ok)
    print(f"{cumplidas} de {len(resultados)} comprobaciones cumplidas")
    return 0 if cumplidas == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
