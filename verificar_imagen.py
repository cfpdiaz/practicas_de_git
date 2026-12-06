"""
verificar_imagen.py - Verifica una imagen Docker en ejecución.

Arranca un contenedor efímero, ejecuta 6 comprobaciones (IMG-1 a IMG-6) y lo
elimina siempre en un bloque ``finally``.
"""

from __future__ import annotations

import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso

IMAGEN = sys.argv[1] if len(sys.argv) > 1 else "asistente-soporte:0.2"
NOMBRE = "verificacion-imagen"
PUERTO = 8099
BASE = f"http://127.0.0.1:{PUERTO}"


def _docker(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", *args], capture_output=True, text=True)


def img1_existe() -> bool:
    r = _docker("image", "inspect", IMAGEN)
    return r.returncode == 0


def img2_responde_salud() -> bool:
    for _ in range(40):
        try:
            with httpx2.Client(base_url=BASE, timeout=3) as cliente:
                r = cliente.get("/salud")
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


def img3_no_root() -> bool:
    r = _docker("exec", NOMBRE, "id", "-u")
    return r.returncode == 0 and r.stdout.strip() != "0"


def img4_sin_claves_ni_git() -> bool:
    r = _docker("exec", NOMBRE, "ls", "-a", "/app")
    salida = r.stdout
    return ".env" not in salida and ".git" not in salida


def img5_tabla_casos() -> bool:
    try:
        with httpx2.Client(base_url=BASE, timeout=10) as cliente:
            for caso in CASOS:
                ok, _, _ = ejecutar_caso(cliente, caso)
                if not ok:
                    return False
        return True
    except Exception:
        return False


def img6_sano() -> bool:
    formato = "{{if .State.Health}}{{.State.Health.Status}}{{else}}sin_healthcheck{{end}}"
    for _ in range(40):
        r = _docker("inspect", "--format", formato, NOMBRE)
        estado = r.stdout.strip()
        if estado in ("healthy", "sin_healthcheck"):
            return True
        time.sleep(0.5)
    return False


def main() -> int:
    resultados: list[tuple[str, bool]] = []

    def agregar(nombre: str, ok: bool) -> None:
        resultados.append((nombre, ok))
        print(f"{'PASA ' if ok else 'FALLA'} {nombre}")

    # IMG-1
    existe = img1_existe()
    agregar("IMG-1 la imagen existe", existe)
    if not existe:
        print(f"La imagen {IMAGEN} no existe; se detiene la verificación.")
        return 1

    # Arrancar el contenedor (se elimina siempre en finally)
    _docker("run", "-d", "--name", NOMBRE, "-p", f"{PUERTO}:8000", IMAGEN)

    try:
        agregar("IMG-2 el contenedor responde en /salud", img2_responde_salud())
        agregar("IMG-3 no corre como administrador", img3_no_root())
        agregar("IMG-4 sin claves ni git dentro", img4_sin_claves_ni_git())
        agregar("IMG-5 la tabla de casos pasa", img5_tabla_casos())
        agregar("IMG-6 el contenedor se declara sano", img6_sano())
    finally:
        _docker("rm", "-f", NOMBRE)

    cumplidas = sum(1 for _, ok in resultados if ok)
    total = len(resultados)
    print(f"{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
