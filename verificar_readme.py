"""
verificar_readme.py - Verifica 8 reglas de calidad de README.md (README-1..8).
"""

from __future__ import annotations

import re
import shlex
import subprocess
import sys
import textwrap
from pathlib import Path

import buscar_secretos
from contar_friccion import normal, secciones

README = Path("README.md")
COMPOSE = Path("compose.yaml")
DOCKERFILE = Path("Dockerfile")
EJEMPLO_ENV = Path(".env.example")
SERVICIO = Path("servicio")

SECCIONES = (
    "requisitos",
    "instalacion",
    "configuracion",
    "arrancar",
    "comprobar",
    "pruebas",
    "decisiones",
    "limitaciones",
    "estructura",
    "problemas",
)
MODULOS = {"pytest", "venv", "uvicorn"}
PERMITIDAS = {".env", ".venv"}
EXTENSIONES = (".py", ".md", ".yaml", ".txt", ".png")

_PATRON_BLOQUE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
_PATRON_INLINE = re.compile(r"`([^`\n]+)`")
_PATRON_VAR_CODIGO = re.compile(
    r"""(?:os\.)?(?:environ\.get|getenv)\(\s*["']([A-Z][A-Z0-9_]*)["']"""
)
_PATRON_VAR_ENV = re.compile(r"^([A-Z][A-Z0-9_]+)=", re.M)
_PATRON_PUERTO_COMPOSE = re.compile(r'-\s*["\']?(\d+):\d+["\']?')
_PATRON_PUERTO_README = re.compile(r"127\.0\.0\.1:(\d+)")
_PATRON_PYTHON_DOCKER = re.compile(r"^FROM\s+python:(\d+\.\d+)", re.M)
_PATRON_PYTHON_README = re.compile(r"\bPython\s+(\d+\.\d+)")


def cuerpo_de(texto: str, clave: str) -> str:
    """Devuelve el cuerpo de la primera sección cuyo título incluye clave."""
    objetivo = normal(clave)
    for titulo, cuerpo in secciones(texto).items():
        if objetivo in titulo:
            return cuerpo
    return ""


def candidatos(texto: str) -> list[str]:
    """Extrae líneas de bloques ```...``` y código en línea sin comentarios."""
    lineas: list[str] = []
    for bloque in _PATRON_BLOQUE.findall(texto):
        for linea in bloque.splitlines():
            limpia = re.sub(r"\s+#.*$", "", linea).strip()
            if not limpia or limpia.startswith("#"):
                continue
            lineas.append(limpia)
    sin_bloques = _PATRON_BLOQUE.sub("", texto)
    for codigo in _PATRON_INLINE.findall(sin_bloques):
        limpia = codigo.strip()
        if not limpia or limpia.startswith("#"):
            continue
        lineas.append(limpia)
    return lineas


def secciones_presentes(texto: str) -> tuple[bool, str]:
    """README-1: exige las 10 secciones requeridas."""
    titulos = list(secciones(texto))
    faltan = [s for s in SECCIONES if not any(s in t for t in titulos)]
    if faltan:
        return False, f"faltan: {', '.join(faltan)}"
    return True, f"{len(SECCIONES)} secciones presentes"


def variables(texto: str) -> tuple[bool, str]:
    """README-2: cruza .env.example, servicio/*.py y configuración."""
    en_ejemplo = set(
        _PATRON_VAR_ENV.findall(EJEMPLO_ENV.read_text(encoding="utf-8"))
    )
    en_codigo: set[str] = set()
    for ruta in sorted(SERVICIO.glob("*.py")):
        en_codigo.update(
            _PATRON_VAR_CODIGO.findall(ruta.read_text(encoding="utf-8"))
        )

    solo_ejemplo = sorted(en_ejemplo - en_codigo)
    if solo_ejemplo:
        faltan_str = ", ".join(solo_ejemplo)
        return False, f"en .env.example sin uso en servicio: {faltan_str}"

    cuerpo = cuerpo_de(texto, "configuracion")
    if not cuerpo.strip():
        return False, "falta seccion de configuracion"

    todas = sorted(en_ejemplo | en_codigo)
    faltan: list[str] = []
    sin_etiqueta: list[str] = []
    lineas_cuerpo = cuerpo.splitlines()
    for var in todas:
        coincidencias = [
            linea
            for linea in lineas_cuerpo
            if re.search(rf"\b{re.escape(var)}\b", linea)
        ]
        if not coincidencias:
            faltan.append(var)
            continue
        etiquetada = any(
            "(secreto)" in normal(linea)
            or "(configuracion)" in normal(linea)
            for linea in coincidencias
        )
        if not etiquetada:
            sin_etiqueta.append(var)

    if faltan:
        return False, f"variables no documentadas: {', '.join(faltan)}"
    if sin_etiqueta:
        vars_str = ", ".join(sin_etiqueta)
        return False, f"sin etiqueta (secreto)/(configuracion): {vars_str}"
    return True, f"{len(todas)} variables documentadas"


def comandos_validos(texto: str) -> tuple[bool, str]:
    """README-3: valida comandos python/python3, cp y pip install -r."""
    vistos = 0
    errores: list[str] = []

    for linea in candidatos(texto):
        try:
            tokens = shlex.split(linea)
        except ValueError:
            continue
        if not tokens:
            continue

        cmd = tokens[0]
        if cmd in ("python", "python3"):
            vistos += 1
            if len(tokens) >= 3 and tokens[1] == "-m":
                modulo = tokens[2]
                if modulo not in MODULOS:
                    errores.append(f"modulo no permitido: {modulo}")
            elif len(tokens) >= 2 and tokens[1].endswith(".py"):
                if not Path(tokens[1]).exists():
                    errores.append(f"archivo inexistente: {tokens[1]}")
            elif len(tokens) >= 2 and not tokens[1].startswith("-"):
                if not Path(tokens[1]).exists():
                    errores.append(f"objetivo inexistente: {tokens[1]}")
        elif cmd == "cp":
            vistos += 1
            args = [t for t in tokens[1:] if not t.startswith("-")]
            if not args or not Path(args[0]).exists():
                origen = args[0] if args else "(vacio)"
                errores.append(f"origen de cp inexistente: {origen}")
        elif (
            cmd in ("pip", "pip3")
            and len(tokens) >= 2
            and tokens[1] == "install"
        ):
            vistos += 1
            if "-r" in tokens:
                idx = tokens.index("-r")
                archivo = tokens[idx + 1] if idx + 1 < len(tokens) else ""
                if not archivo or not Path(archivo).exists():
                    nombre = archivo or "(vacio)"
                    errores.append(f"requirements inexistente: {nombre}")

    if vistos == 0:
        return False, "sin comandos python, cp o pip"
    if errores:
        return False, "; ".join(errores)
    return True, f"{vistos} comandos validos"


def rutas_validas(texto: str) -> tuple[bool, str]:
    """README-4: valida rutas entre comillas invertidas sin espacios."""
    sin_bloques = _PATRON_BLOQUE.sub("", texto)
    vistas: set[str] = set()
    faltan: list[str] = []

    for cadena in _PATRON_INLINE.findall(sin_bloques):
        if " " in cadena or "\t" in cadena:
            continue
        if not ("/" in cadena or cadena.endswith(EXTENSIONES)):
            continue
        if (
            cadena.startswith("/")
            or cadena.startswith("http")
            or cadena.rstrip("/") in PERMITIDAS
            or any(c in cadena for c in "{}*<>=")
        ):
            continue
        vistas.add(cadena)
        if not Path(cadena).exists():
            faltan.append(cadena)

    if not vistas:
        return False, "no se encontraron rutas citadas"
    if faltan:
        return False, f"rutas inexistentes: {', '.join(sorted(set(faltan)))}"
    return True, f"{len(vistas)} rutas validas"


def puertos(texto: str) -> tuple[bool, str]:
    """README-5: compara puertos de compose.yaml con 127.0.0.1:PUERTO."""
    esperados = set(
        _PATRON_PUERTO_COMPOSE.findall(COMPOSE.read_text(encoding="utf-8"))
    )
    citados = set(_PATRON_PUERTO_README.findall(texto))
    faltan = sorted(esperados - citados)
    sobran = sorted(citados - esperados)
    if faltan or sobran:
        partes = []
        if faltan:
            partes.append(f"faltan {', '.join(faltan)}")
        if sobran:
            partes.append(f"sobran {', '.join(sobran)}")
        return False, "; ".join(partes)
    return True, f"puertos {', '.join(sorted(esperados))} documentados"


def sin_secretos(texto: str) -> tuple[bool, str]:
    """README-6: revisa línea por línea con patrones de buscar_secretos."""
    for num, linea in enumerate(texto.splitlines(), 1):
        m = buscar_secretos.CLAVE_GOOGLE.search(linea)
        if m:
            oculto = buscar_secretos.ocultar(m.group(0))
            return False, f"linea {num}: clave {oculto}"
        m = buscar_secretos.ASIGNACION.search(linea)
        if m:
            oculto = buscar_secretos.ocultar(m.group(1))
            return False, f"linea {num}: secreto {oculto}"
    return True, "sin secretos expuestos"


def version_de_python(texto: str) -> tuple[bool, str]:
    """README-7: compara FROM python:X.Y de Dockerfile contra README."""
    m = _PATRON_PYTHON_DOCKER.search(DOCKERFILE.read_text(encoding="utf-8"))
    if not m:
        return False, "no se encontro FROM python:X.Y en Dockerfile"
    esperada = m.group(1)
    citadas = set(_PATRON_PYTHON_README.findall(texto))
    if citadas != {esperada}:
        return (
            False,
            f"esperada Python {esperada}, encontradas {sorted(citadas)}",
        )
    return True, f"Python {esperada}"


def pruebas_ejecutan(texto: str) -> tuple[bool, str]:
    """README-8: exige 'python -m pytest -q' en README y ejecuta pytest."""
    if "python -m pytest -q" not in texto:
        return False, "falta 'python -m pytest -q' en README.md"
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x"],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        resumen = (r.stdout + r.stderr).strip().splitlines()[-1:] or ["error"]
        return False, f"pytest fallo: {resumen[0]}"
    m = re.search(r"(\d+\s+passed[^\n]*)", r.stdout)
    detalle = m.group(1) if m else "ok"
    return True, detalle


def verificar(texto: str) -> list[tuple[str, str, tuple[bool, str]]]:
    """Ejecuta las 8 comprobaciones sobre el contenido de un README."""
    return [
        ("README-1", "secciones presentes", secciones_presentes(texto)),
        ("README-2", "variables documentadas", variables(texto)),
        ("README-3", "comandos validos", comandos_validos(texto)),
        ("README-4", "rutas validas", rutas_validas(texto)),
        ("README-5", "puertos documentados", puertos(texto)),
        ("README-6", "sin secretos", sin_secretos(texto)),
        ("README-7", "version de Python", version_de_python(texto)),
        ("README-8", "pruebas ejecutan", pruebas_ejecutan(texto)),
    ]


def main() -> int:
    """Imprime el resumen de las 8 reglas y devuelve 0 si todas pasan."""
    texto = README.read_text(encoding="utf-8")
    comprobaciones = verificar(texto)
    cumplidas = 0
    for codigo, nombre, (ok, evidencia) in comprobaciones:
        linea = f"{'PASA' if ok else 'FALLA'} {codigo} {nombre}: {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))
        if ok:
            cumplidas += 1
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
