"""
registrar_ejecucion.py - Registro de una ejecución completa documentada (Bloque 41 Parte 1).

Genera y mantiene actualizado ``docs/registro_ejecucion.md`` con la zona automática
entre ``<!-- AUTO:INICIO -->`` y ``<!-- AUTO:FIN -->``, preservando las secciones
manuales que el desarrollador escribe debajo de ``<!-- AUTO:FIN -->``.
"""

from __future__ import annotations

import json
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from escenarios import ESCENARIOS

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")

INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

# Patrones de secreto (mismos que buscar_secretos.py)
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
PATRON_NOMBRE = re.compile(r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*\b")
ASIGNACION = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*[ \t]*=[ \t]*(?!\$\{?)(\S+)"
)
ASIGNACION_PY = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*[ \t]*=[ \t]*['\"]([^'\"]+)['\"]"
)

# ---------------------------------------------------------------------------
# Componentes del sistema
# ---------------------------------------------------------------------------

COMPONENTES: list[tuple[str, str, str]] = [
    ("Contenedor interfaz", "real", "Servidor web FastAPI en puerto 8080 que reenvía a la API."),
    ("Contenedor API", "real", "Servidor FastAPI en puerto 8000 que ejecuta lógica de negocio."),
    ("Recuperación en memoria", "simulado", "Función recuperar() con coincidencia léxica sobre BENEFICIOS."),
    ("Datos y reglas de RRHH", "simulado", "BENEFICIOS y PATRONES_INYECCION definidos en servicio/logica.py."),
]

# ---------------------------------------------------------------------------
# Plantilla de parte manual
# ---------------------------------------------------------------------------

PARTE_MANUAL = """## Qué se observó

[COMPLETAR]

## Qué no se probó

[COMPLETAR]

## Siguiente paso

[COMPLETAR]
"""


# ---------------------------------------------------------------------------
# Utilidades de git y docker
# ---------------------------------------------------------------------------

def commit_del_codigo() -> str:
    """Devuelve el hash corto del commit HEAD y si hay cambios sin confirmar."""
    r = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        return "desconocido (error al leer commit)"
    hash_corto = r.stdout.strip()

    r2 = subprocess.run(
        ["git", "status", "--porcelain", "--", ".", ":!docs/registro_ejecucion.md"],
        capture_output=True, text=True,
    )
    cambios = r2.stdout.strip() != ""
    sufijo = " (con cambios sin confirmar)" if cambios else " (sin cambios)"
    return f"{hash_corto}{sufijo}"


def imagenes() -> list[dict[str, str]]:
    """Consulta docker compose ps --format json devolviendo lista de dicts."""
    r = subprocess.run(
        ["docker", "compose", "ps", "--format", "json"],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        return []

    resultado: list[dict[str, str]] = []
    for linea in r.stdout.strip().splitlines():
        if not linea.strip():
            continue
        try:
            obj = json.loads(linea)
        except json.JSONDecodeError:
            continue
        entrada: dict[str, str] = {}
        for clave, valor in obj.items():
            clave_norm = str(clave).lower()
            entrada[clave_norm] = str(valor)
        resultado.append(entrada)
    return resultado


def pruebas() -> tuple[int, int]:
    """Ejecuta pytest -q y devuelve (pasan, fallan)."""
    # Usar el python del entorno virtual
    import os
    venv_python = os.path.join(os.path.dirname(__file__), ".venv", "Scripts", "python.exe")
    python_exe = sys.executable if not os.path.exists(venv_python) else venv_python
    r = subprocess.run(
        [python_exe, "-m", "pytest", "-q"],
        capture_output=True, text=True,
    )
    salida = r.stdout + r.stderr
    m = re.search(r"(\d+) passed", salida)
    pasan = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) failed", salida)
    fallan = int(m.group(1)) if m else 0
    return pasan, fallan


def iteraciones() -> tuple[int, int]:
    """Lee docs/bitacora_ajustes.md y cuenta filas de iteración y conservadas."""
    if not BITACORA.exists():
        return 0, 0
    texto = BITACORA.read_text(encoding="utf-8")
    filas = 0
    conservadas = 0
    for linea in texto.splitlines():
        linea_strip = linea.strip()
        if linea_strip.startswith("| ") and linea_strip[2].isdigit():
            filas += 1
            if "| conservar |" in linea_strip:
                conservadas += 1
    return filas, conservadas


def obtener_modelo_activo() -> str:
    """Consulta /salud en la API para obtener el modelo activo."""
    try:
        r = httpx2.get(f"{ee.DESTINOS['api']}/salud", timeout=5)
        if r.status_code == 200:
            data = r.json()
            return data.get("modelo_activo", "desconocido")
    except Exception:
        pass
    return "desconocido"


# ---------------------------------------------------------------------------
# Zona automática
# ---------------------------------------------------------------------------


def zona_automatica() -> str:
    """Ejecuta ee.correr("interfaz") en vivo y construye el Markdown de la zona."""
    modelo_activo = obtener_modelo_activo()
    resultado = ee.correr("http://127.0.0.1:8080", es_interfaz=True)
    cumplidos = resultado["cumplidos"]
    total = resultado["total"]
    fallos = resultado["fallos"]
    detalles = resultado["detalles"]

    pasan, fallan = pruebas()
    hechas, conservadas = iteraciones()

    # Formatear imágenes como string
    img_list = imagenes()
    if img_list:
        imagenes_str = "; ".join(
            f"{e.get('service', '?')}: {e.get('image', '?')}, {e.get('state', '?')}"
            for e in img_list
        )
    else:
        imagenes_str = "no disponible"

    lineas: list[str] = []
    lineas.append(f"Ejecutado: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    lineas.append("")
    lineas.append("## Ejecución")
    lineas.append("")
    lineas.append("| Campo | Valor |")
    lineas.append("|---|---|")
    lineas.append(f"| Fecha (UTC) | {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} |")
    lineas.append(f"| Commit del código | {commit_del_codigo()} |")
    lineas.append(f"| Python | {platform.python_version()} |")
    lineas.append(f"| Imágenes | {imagenes_str} |")
    lineas.append(f"| Modelo | {modelo_activo} |")
    lineas.append("")
    lineas.append("## Componentes")
    lineas.append("")
    lineas.append("| Componente | Modo | Detalle |")
    lineas.append("|---|---|---|")
    for nombre, modo, detalle in COMPONENTES:
        lineas.append(f"| {nombre} | {modo} | {detalle} |")
    # Fila dinámica del modelo activo
    if modelo_activo == "respaldo":
        lineas.append(f"| Modelo | respaldo | ModeloRespaldo, porque el modelo real no esta listo |")
    elif modelo_activo == "real":
        lineas.append(f"| Modelo | real | ModeloReal, cliente Gemini integrado |")
    elif modelo_activo == "simulado":
        lineas.append(f"| Modelo | simulado | ModeloSimulado, modo por defecto |")
    elif modelo_activo == "ninguno":
        lineas.append(f"| Modelo | ninguno | Ninguno, modelo real no disponible y respaldo deshabilitado |")
    else:
        lineas.append(f"| Modelo | {modelo_activo} | Estado desconocido |")
    lineas.append("")
    lineas.append("## Resultados")
    lineas.append("")
    lineas.append(f"- Escenarios: {cumplidos} de {total} cumplidos (por la interfaz).")
    lineas.append(f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan.")
    lineas.append(f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas (ver docs/bitacora_ajustes.md).")
    lineas.append("")
    lineas.append("| Escenario | Categoría | Resultado |")
    lineas.append("|---|---|---|")
    for escenario in ESCENARIOS:
        eid = escenario["id"]
        categoria = escenario["categoria"]
        estado_ok, estado_msg = detalles.get(eid, (False, "sin ejecutar"))
        resultado_texto = "pasa" if estado_ok else "falla"
        lineas.append(f"| {eid} | {categoria} | {resultado_texto} |")
    lineas.append("")
    lineas.append("---")
    lineas.append("")

    return "\n".join(lineas)


# ---------------------------------------------------------------------------
# Detección de secretos
# ---------------------------------------------------------------------------

# Patrones de secreto (mismos que buscar_secretos.py)
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
PATRON_NOMBRE = re.compile(r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*\b")
ASIGNACION = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*[ \t]*=[ \t]*(?!\$\{?)(\S+)"
)
ASIGNACION_PY = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*[ \t]*=[ \t]*['\"]([^'\"]+)['\"]"
)


def con_forma_de_secreto(texto: str) -> bool:
    """Devuelve True si el texto contiene un patrón de secreto."""
    if CLAVE_GOOGLE.search(texto):
        return True
    for linea in texto.splitlines():
        m = ASIGNACION_PY.search(linea) if ".py" in linea else ASIGNACION.search(linea)
        if m:
            return True
    return False


# ---------------------------------------------------------------------------
# Armado del documento
# ---------------------------------------------------------------------------

def armar(zona: str, previo: str | None) -> str:
    """Arma el documento completo.

    Si previo existe y contiene INICIO y FIN, reemplaza solo lo comprendido
    entre ambas marcas preservando todo lo posterior (incluida la parte manual).
    Si no existe, crea el documento completo con PARTE_MANUAL.
    """
    if previo is not None and INICIO in previo and FIN in previo:
        antes = previo.split(INICIO, 1)[0]
        despues = previo.split(FIN, 1)[1]
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"
    else:
        return f"{INICIO}\n{zona}\n{FIN}\n{PARTE_MANUAL}"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    """Punto de entrada principal."""
    import ejecutar_escenarios as ee_mod

    # 1. Comprobar salud del servicio en interfaz
    try:
        r = httpx2.get(f"{ee.DESTINOS['interfaz']}/salud", timeout=5)
        if r.status_code != 200:
            print("La solución no responde: ejecuta docker compose up -d")
            return 1
    except Exception as e:
        print("La solución no responde: ejecuta docker compose up -d")
        return 1

    # 2. Construir zona y texto
    zona = zona_automatica()
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else None
    texto = armar(zona, previo)

    # 3. Comprobar que no tenga forma de secreto
    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribio.")
        return 1

    # 4. Escribir el registro
    REGISTRO.write_text(texto, encoding="utf-8")
    print("Registro escrito en docs/registro_ejecucion.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())