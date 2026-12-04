"""
verificar_ficha.py - Verificador del Paso 5 del Bloque 33.

Valida que ``docs/ficha_diseno_funcional.md`` cumpla la estructura de las 5
secciones del Bloque 33 y que los nombres de componentes de la Sección 3
coincidan con las cajas de ``docs/diagrama_arquitectura.png`` (generadas por
``generar_diagrama.py``).

Sale con código 0 si todo está OK, o 1 si detecta algún problema.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
FICHA = RAIZ / "docs" / "ficha_diseno_funcional.md"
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

PENDIENTE = "[PENDIENTE: se completa en el Bloque 34]"


def _normalizar(texto: str) -> str:
    """Minúsculas y sin acentos, para comparaciones tolerantes."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


def _secciones(contenido: str) -> dict[int, str]:
    """Devuelve {n: texto_de_la_seccion} separando por encabezados '## N.'."""
    lineas = contenido.splitlines()
    indices: dict[int, int] = {}
    for i, linea in enumerate(lineas):
        m = re.match(r"^## (\d)\.", linea)
        if m:
            indices[int(m.group(1))] = i

    secciones: dict[int, str] = {}
    for n in sorted(indices):
        inicio = indices[n] + 1
        fin = indices.get(n + 1, len(lineas))
        secciones[n] = "\n".join(lineas[inicio:fin])
    return secciones


def _cajas_diagrama() -> list[str]:
    """Extrae los nombres de las cajas desde generar_diagrama.py."""
    if not GENERADOR.exists():
        return []
    codigo = GENERADOR.read_text(encoding="utf-8")
    return re.findall(
        r'_caja\(ax,\s*[^,]+,\s*[^,]+,\s*[^,]+,\s*[^,]+,\s*"([^"]+)"', codigo
    )


def _contar_rf_rnf(seccion2: str) -> tuple[list[str], list[str]]:
    rfs = re.findall(r"RF-\d+", seccion2)
    rnfs = re.findall(r"RNF-\d+", seccion2)
    return rfs, rnfs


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


def main() -> int:
    errores: list[str] = []

    if not FICHA.exists():
        print(f"ERROR: no existe {FICHA}")
        return 1

    contenido = FICHA.read_text(encoding="utf-8")

    # 1) Diagrama presente
    if not DIAGRAMA.exists():
        errores.append("Falta docs/diagrama_arquitectura.png")

    # 2) Las 5 secciones
    for encabezado in ENCABEZADOS:
        if encabezado not in contenido:
            errores.append(f"Falta el encabezado: {encabezado}")

    secciones = _secciones(contenido)

    # 3) Sección 1: problema de negocio
    sec1 = secciones.get(1, "")
    if sec1:
        norm1 = _normalizar(sec1)
        if "estimacion" not in norm1:
            errores.append("Sección 1: falta la palabra 'estimación' junto a la cifra")
        for palabra in PALABRAS_PROHIBIDAS_SECCION1:
            if re.search(rf"\b{re.escape(palabra)}\b", norm1):
                errores.append(f"Sección 1: nombra la solución ('{palabra}')")
    else:
        errores.append("Sección 1: no encontrada")

    # 4) Sección 2: requerimientos y alcance
    sec2 = secciones.get(2, "")
    if sec2:
        if "### Requerimientos funcionales" not in sec2:
            errores.append("Sección 2: falta '### Requerimientos funcionales'")
        if "### Requerimientos no funcionales" not in sec2:
            errores.append("Sección 2: falta '### Requerimientos no funcionales'")
        if "### Alcance" not in sec2:
            errores.append("Sección 2: falta '### Alcance'")

        rfs, rnfs = _contar_rf_rnf(sec2)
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

    # 5) Sección 3: arquitectura + alineación con las cajas del diagrama
    sec3 = secciones.get(3, "")
    if sec3:
        if "Diagrama: docs/diagrama_arquitectura.png" not in sec3:
            errores.append("Sección 3: falta 'Diagrama: docs/diagrama_arquitectura.png'")

        norm3 = _normalizar(sec3)
        decisiones = ["Modelo", "Chroma", "Orquestacion", "FastAPI", "Docker"]
        for decision in decisiones:
            if _normalizar(decision) not in norm3:
                errores.append(f"Sección 3: falta la decisión '{decision}'")

        cajas = _cajas_diagrama()
        for caja in cajas:
            if _normalizar(caja) not in norm3:
                errores.append(
                    f"Sección 3: la caja '{caja}' del diagrama no aparece en el texto"
                )
    else:
        errores.append("Sección 3: no encontrada")

    # 6) Secciones 4 y 5: pendientes del Bloque 34
    for n in (4, 5):
        sec = secciones.get(n, "")
        if sec and PENDIENTE not in sec:
            errores.append(f"Sección {n}: falta '{PENDIENTE}'")
        if n in (4, 5) and not sec:
            errores.append(f"Sección {n}: no encontrada")

    if errores:
        print("verificar_ficha.py: ERRORES detectados:")
        for error in errores:
            print(f"  - {error}")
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
