"""
verificar_dockerfile.py - Verifica 7 reglas de un Dockerfile.

Acepta una ruta opcional por ``sys.argv[1]`` (por defecto ``"Dockerfile"``),
imprime ``PASA``/``FALLA`` por regla y termina con ``sys.exit(0)`` si cumple
7/7, o ``sys.exit(1)`` si no.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PATRON_SECRETO = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.IGNORECASE)


def _leer_lineas(ruta: str) -> list[str]:
    return Path(ruta).read_text(encoding="utf-8").splitlines()


def df1_imagen_base(lineas: list[str]) -> bool:
    """FROM con etiqueta no vacía y distinta de 'latest'."""
    for linea in lineas:
        s = linea.strip()
        if s.upper().startswith("FROM"):
            rest = s.split(None, 1)[1] if len(s.split(None, 1)) > 1 else ""
            imagen = rest.split()[0] if rest else ""
            if ":" in imagen:
                etiqueta = imagen.split(":", 1)[1]
            else:
                etiqueta = ""
            return etiqueta != "" and etiqueta.lower() != "latest"
    return False


def df2_dependencias_antes(lineas: list[str]) -> bool:
    """COPY requirements antes de pip install, y ambos antes de otro COPY."""
    idx_req: int | None = None
    idx_pip: int | None = None
    idx_otro_copy: int | None = None

    for i, linea in enumerate(lineas):
        upper = linea.strip().upper()
        if idx_req is None and upper.startswith("COPY") and "REQUIREMENTS" in upper:
            idx_req = i
        if idx_pip is None and upper.startswith("RUN") and "PIP INSTALL" in upper:
            idx_pip = i
        if idx_otro_copy is None and upper.startswith("COPY") and "REQUIREMENTS" not in upper:
            idx_otro_copy = i

    if idx_req is None or idx_pip is None:
        return False
    if idx_req >= idx_pip:
        return False
    if idx_otro_copy is not None and idx_otro_copy < idx_pip:
        return False
    return True


def df3_escucha_afuera(lineas: list[str]) -> bool:
    """CMD o ENTRYPOINT contiene '0.0.0.0'."""
    for linea in lineas:
        s = linea.strip()
        if s.upper().startswith(("CMD", "ENTRYPOINT")):
            if "0.0.0.0" in s:
                return True
    return False


def df4_usuario(lineas: list[str]) -> bool:
    """El último USER existe y no es 'root' ni '0'."""
    ultimo: str | None = None
    for linea in lineas:
        s = linea.strip()
        if s.upper().startswith("USER"):
            ultimo = s.split(None, 1)[1] if len(s.split(None, 1)) > 1 else ""
    if ultimo is None:
        return False
    return ultimo.lower() not in ("root", "0")


def df5_sin_secretos(lineas: list[str]) -> bool:
    """Ningún ENV/ARG con nombre KEY|TOKEN|SECRET|PASSWORD."""
    for linea in lineas:
        s = linea.strip()
        if not s.upper().startswith(("ENV", "ARG")):
            continue
        rest = s.split(None, 1)[1] if len(s.split(None, 1)) > 1 else ""
        for token in rest.split():
            nombre = token.split("=", 1)[0]
            if PATRON_SECRETO.search(nombre):
                return False
    return True


def df6_dockerignore(ruta_dockerfile: str) -> bool:
    """Existe .dockerignore y contiene .env, .git y .venv."""
    ruta_ignore = Path(ruta_dockerfile).parent / ".dockerignore"
    if not ruta_ignore.exists():
        return False
    contenido = ruta_ignore.read_text(encoding="utf-8")
    return all(marca in contenido for marca in (".env", ".git", ".venv"))


def df7_healthcheck(lineas: list[str]) -> bool:
    """Existe la instrucción HEALTHCHECK."""
    return any(linea.strip().upper().startswith("HEALTHCHECK") for linea in lineas)


def main() -> int:
    ruta = sys.argv[1] if len(sys.argv) > 1 else "Dockerfile"
    if not Path(ruta).exists():
        print(f"FALLA: no existe el archivo {ruta}")
        return 1

    lineas = _leer_lineas(ruta)

    reglas = [
        ("DF-1", "imagen base con version fija", df1_imagen_base(lineas)),
        ("DF-2", "dependencias antes del codigo", df2_dependencias_antes(lineas)),
        ("DF-3", "el servicio escucha hacia afuera", df3_escucha_afuera(lineas)),
        ("DF-4", "usuario sin privilegios", df4_usuario(lineas)),
        ("DF-5", "sin secretos en la imagen", df5_sin_secretos(lineas)),
        ("DF-6", ".dockerignore con lo sensible", df6_dockerignore(ruta)),
        ("DF-7", "comprobacion de salud", df7_healthcheck(lineas)),
    ]

    cumplidas = 0
    for identificador, descripcion, ok in reglas:
        print(f"{'PASA ' if ok else 'FALLA'} {identificador} {descripcion}")
        if ok:
            cumplidas += 1

    print(f"{cumplidas} de {len(reglas)} reglas cumplidas")
    return 0 if cumplidas == len(reglas) else 1


if __name__ == "__main__":
    sys.exit(main())
