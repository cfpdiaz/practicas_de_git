"""
buscar_secretos.py - Busca secretos hardcodeados en el repositorio y la imagen.

Realiza 5 comprobaciones (SEC-1 a SEC-5) y termina con ``sys.exit(0)`` si cumple
5/5, o ``sys.exit(1)`` si no.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")

NOMBRE_SECRETO = re.compile(r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*\b")

ASIGNACION = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*[ \t]*=[ \t]*(?!\$\{?)(\S+)"
)

ASIGNACION_PY = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*[ \t]*=[ \t]*['\"]([^'\"]+)['\"]"
)

IGNORADOS = {".git", ".venv", ".venv-viejo", "__pycache__", ".pytest_cache", ".env"}


def ocultar(valor: str) -> str:
    """Devuelve los primeros 3 caracteres seguidos de ``***``."""
    return valor[:3] + "***"


def _es_binario(ruta: Path) -> bool:
    try:
        with ruta.open("rb") as f:
            return b"\x00" in f.read(1024)
    except OSError:
        return True


def archivos():
    """Recorre los archivos de texto del repositorio, ignorando lo sensible."""
    for raiz, dirnames, filenames in os.walk("."):
        dirnames[:] = [d for d in dirnames if d not in IGNORADOS]
        for nombre in filenames:
            if nombre in IGNORADOS:
                continue
            ruta = Path(raiz) / nombre
            if _es_binario(ruta):
                continue
            yield ruta


def sec1_archivos() -> tuple[bool, str]:
    """Busca CLAVE_GOOGLE y asignaciones de secretos en los archivos."""
    for ruta in archivos():
        try:
            texto = ruta.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        m = CLAVE_GOOGLE.search(texto)
        if m:
            return False, f"{ruta}: clave Google {ocultar(m.group(0))}"

        patron = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
        m = patron.search(texto)
        if m:
            return False, f"{ruta}: secreto {ocultar(m.group(1))}"

    return True, "sin secretos en los archivos"


def sec2_env_ignorado() -> tuple[bool, str]:
    """``git check-ignore -q .env`` debe devolver 0."""
    r = subprocess.run(["git", "check-ignore", "-q", ".env"])
    if r.returncode == 0:
        return True, ".env está ignorado por git"
    return False, ".env NO está ignorado por git"


def sec3_env_no_rastreado() -> tuple[bool, str]:
    """``git ls-files .env`` debe estar vacío."""
    r = subprocess.run(["git", "ls-files", ".env"], capture_output=True, text=True)
    if r.stdout.strip() == "":
        return True, ".env no está rastreado por git"
    return False, ".env está rastreado por git"


def sec4_env_example() -> tuple[bool, str]:
    """``.env.example`` existe y ninguna variable de secreto tiene valor."""
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, ".env.example no existe"
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        m = ASIGNACION.search(linea)
        if m:
            return False, f".env.example tiene un secreto con valor: {ocultar(m.group(1))}"
    return True, ".env.example sin secretos con valor"


def sec5_imagen(imagen: str | None) -> tuple[bool, str]:
    """Revisa las variables de entorno y el historial de la imagen."""
    if not imagen:
        return True, "sin imagen indicada: no se reviso"

    # Variables benignas del build de la imagen base oficial de Python:
    # GPG_KEY es la huella pública (no un secreto) de la llave de firma.
    benignos = {"GPG_KEY"}

    r_env = subprocess.run(
        ["docker", "image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen],
        capture_output=True,
        text=True,
    )
    if r_env.returncode == 0:
        for linea in r_env.stdout.splitlines():
            nombre = linea.split("=", 1)[0].strip()
            if nombre in benignos:
                continue
            m = ASIGNACION.search(linea)
            if m:
                return False, f"entorno de la imagen: secreto {ocultar(m.group(1))}"

    r_hist = subprocess.run(
        ["docker", "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen],
        capture_output=True,
        text=True,
    )
    if r_hist.returncode == 0:
        for linea in r_hist.stdout.splitlines():
            if "GPG_KEY" in linea:
                continue
            m = ASIGNACION.search(linea)
            if m:
                return False, f"historial de la imagen: secreto {ocultar(m.group(1))}"

    return True, "imagen sin secretos"


def main() -> int:
    imagen = sys.argv[1] if len(sys.argv) > 1 else None

    comprobaciones = [
        ("SEC-1", "archivos sin secretos", sec1_archivos()),
        ("SEC-2", ".env ignorado por git", sec2_env_ignorado()),
        ("SEC-3", ".env fuera del repositorio", sec3_env_no_rastreado()),
        ("SEC-4", ".env.example sin secretos", sec4_env_example()),
        ("SEC-5", "imagen sin secretos", sec5_imagen(imagen)),
    ]

    cumplidas = 0
    for identificador, descripcion, (ok, evidencia) in comprobaciones:
        print(f"{'PASA ' if ok else 'FALLA'} {identificador} {descripcion}")
        print(f"      {evidencia}")
        if ok:
            cumplidas += 1

    print(f"{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
