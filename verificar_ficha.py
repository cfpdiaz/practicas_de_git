"""
verificar_ficha.py - Verificador de la ficha de diseño funcional (Bloques 33/34).

Valida las secciones 1 a 3 y la alineación 1:1 con las cajas del diagrama, y
expone las exportaciones que consumen los scripts del Bloque 34:

- ``RUTA``: ruta relativa de la ficha.
- ``leer_secciones(texto)``: devuelve ``{num: (titulo, cuerpo)}``.
- ``verificar(texto)``: devuelve ``(errores, avisos)`` para las secciones 1 a 3.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
RUTA = "docs/ficha_diseno_funcional.md"
FICHA = RAIZ / RUTA
DIAGRAMA = RAIZ / "docs" / "diagrama_arquitectura.png"
GENERADOR = RAIZ / "generar_diagrama.py"

ENCABEZADOS = [
    "## 1. Problema de negocio",
    "## 2. Requerimientos y alcance (MVP)",
    "## 3. Arquitectura de la solución",
    "## 4. Criterios de aceptación",
    "## 5. Plan de construcción por hitos",
]

PALABRAS_PROHIBIDAS_SECCION1 = ["chatbot", "rag", "modelo", "llm", "inteligencia artificial"]


def _normalizar(texto: str) -> str:
    """Minúsculas y sin acentos, para comparaciones tolerantes."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


def leer_secciones(texto: str) -> dict[int, tuple[str, str]]:
    """Devuelve ``{num: (titulo, cuerpo)}`` por cada encabezado ``## N. ...``."""
    secciones: dict[int, tuple[str, str]] = {}
    actual: int | None = None
    titulo = ""
    cuerpo: list[str] = []

    for linea in texto.splitlines():
        m = re.match(r"^## (\d+)\.\s*(.*)$", linea)
        if m:
            if actual is not None:
                secciones[actual] = (titulo, "\n".join(cuerpo))
            actual = int(m.group(1))
            titulo = m.group(2).strip()
            cuerpo = []
        else:
            if actual is not None:
                cuerpo.append(linea)

    if actual is not None:
        secciones[actual] = (titulo, "\n".join(cuerpo))
    return secciones


def _cajas_diagrama() -> list[str]:
    """Extrae los nombres de las cajas desde generar_diagrama.py."""
    if not GENERADOR.exists():
        return []
    codigo = GENERADOR.read_text(encoding="utf-8")
    return re.findall(
        r'_caja\(ax,\s*[^,]+,\s*[^,]+,\s*[^,]+,\s*[^,]+,\s*"([^"]+)"', codigo
    )


def _rnf_con_numero(seccion2: str) -> bool:
    """True si cada línea '- RNF-xx' contiene un dígito medible."""
    lineas_rnf = [linea for linea in seccion2.splitlines() if re.match(r"^\s*-\s*RNF-\d+", linea)]
    return bool(lineas_rnf) and all(re.search(r"\d", linea) for linea in lineas_rnf)


def _imprescindibles(seccion2: str) -> list[str]:
    """Items bajo 'Imprescindible:' (hasta 'Deseable:')."""
    m = re.search(r"Imprescindible:\s*(.*?)(?:Deseable:|$)", seccion2, re.DOTALL)
    if not m:
        return []
    return re.findall(r"^\s*-\s*(.+)$", m.group(1), re.MULTILINE)


def verificar(texto: str) -> tuple[list[str], list[str]]:
    """Valida las secciones 1 a 3. Devuelve ``(errores, avisos)``.

    No marca error por las secciones 4 y 5: si ya fueron completadas (sin
    ``[PENDIENTE``), simplemente no se evalúan aquí.
    """
    errores: list[str] = []
    avisos: list[str] = []

    for encabezado in ENCABEZADOS:
        if encabezado not in texto:
            errores.append(f"Falta el encabezado: {encabezado}")

    secciones = leer_secciones(texto)

    # --- Sección 1: problema de negocio -------------------------------------
    sec1 = secciones.get(1, ("", ""))[1]
    if sec1:
        norm1 = _normalizar(sec1)
        if "estimacion" not in norm1:
            errores.append("Sección 1: falta la palabra 'estimación' junto a la cifra")
        for palabra in PALABRAS_PROHIBIDAS_SECCION1:
            if re.search(rf"\b{re.escape(palabra)}\b", norm1):
                errores.append(f"Sección 1: nombra la solución ('{palabra}')")
    else:
        errores.append("Sección 1: no encontrada")

    # --- Sección 2: requerimientos y alcance ---------------------------------
    sec2 = secciones.get(2, ("", ""))[1]
    if sec2:
        if "### Requerimientos funcionales" not in sec2:
            errores.append("Sección 2: falta '### Requerimientos funcionales'")
        if "### Requerimientos no funcionales" not in sec2:
            errores.append("Sección 2: falta '### Requerimientos no funcionales'")
        if "### Alcance" not in sec2:
            errores.append("Sección 2: falta '### Alcance'")

        rfs = re.findall(r"RF-\d{2}", sec2)
        rnfs = re.findall(r"RNF-\d{2}", sec2)
        if len(rfs) < 3:
            errores.append(f"Sección 2: se requieren al menos 3 RF (encontrados {len(rfs)})")
        if len(rnfs) < 2:
            errores.append(f"Sección 2: se requieren al menos 2 RNF (encontrados {len(rnfs)})")
        if rnfs and not _rnf_con_numero(sec2):
            errores.append("Sección 2: algún RNF no tiene número medible")

        for linea in ("Imprescindible:", "Deseable:", "Fuera de alcance:"):
            if linea not in sec2:
                errores.append(f"Sección 2: falta la línea exacta '{linea}'")

        imprescindibles = _imprescindibles(sec2)
        if len(imprescindibles) > 5:
            errores.append(f"Sección 2: más de 5 imprescindibles ({len(imprescindibles)})")
    else:
        errores.append("Sección 2: no encontrada")

    # --- Sección 3: arquitectura --------------------------------------------
    sec3 = secciones.get(3, ("", ""))[1]
    if sec3:
        if "Diagrama: docs/diagrama_arquitectura.png" not in sec3:
            errores.append("Sección 3: falta 'Diagrama: docs/diagrama_arquitectura.png'")

        norm3 = _normalizar(sec3)
        for decision in ("Modelo", "Chroma", "Orquestacion", "FastAPI", "Docker"):
            if _normalizar(decision) not in norm3:
                errores.append(f"Sección 3: falta la decisión '{decision}'")

        for caja in _cajas_diagrama():
            if _normalizar(caja) not in norm3:
                errores.append(f"Sección 3: la caja '{caja}' del diagrama no aparece en el texto")
    else:
        errores.append("Sección 3: no encontrada")

    return errores, avisos


def main() -> int:
    if not FICHA.exists():
        print(f"ERROR: no existe {FICHA}")
        return 1

    texto = FICHA.read_text(encoding="utf-8")
    errores, avisos = verificar(texto)

    if not DIAGRAMA.exists():
        errores.append("Falta docs/diagrama_arquitectura.png")

    if errores:
        print("verificar_ficha.py: ERRORES detectados:")
        for error in errores:
            print(f"  - {error}")
        for aviso in avisos:
            print(f"  [aviso] {aviso}")
        return 1

    print("verificar_ficha.py: OK — la ficha cumple la estructura del Bloque 33.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
