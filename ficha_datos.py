"""
ficha_datos.py - Carga y parseo de la ficha de diseño funcional (Bloque 34).

Expone ``cargar(ruta=RUTA)`` que devuelve un diccionario con los datos
estructurados de la ficha, reutilizando ``verificar_ficha.RUTA`` y
``verificar_ficha.leer_secciones``.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from verificar_ficha import RUTA, leer_secciones

# Regex exactas (corregidas) del Bloque 34.
NUMERO = r"(\d+(?:[.,]\d+)?)"
patron_ca = r"(?m)^- (CA-\d{2}) \(([^)]*)\): (.+)$"
patron_h = rf"(?m)^- (H\d+) \({NUMERO} h\): (.+)$"


def _extraer_ids(seccion2: str, prefijo: str) -> list[str]:
    """Devuelve los IDs únicos y ordenados (ej. RF-01) presentes en la sección 2."""
    return sorted(set(re.findall(rf"{prefijo}-\d{{2}}", seccion2)))


def _extraer_alcance(seccion2: str) -> tuple[list[str], list[str], list[str]]:
    """Devuelve (imprescindibles, deseables, fuera) desde la subsección Alcance."""
    imprescindibles: list[str] = []
    deseables: list[str] = []
    fuera: list[str] = []
    actual = None

    for linea in seccion2.splitlines():
        if linea.strip() == "Imprescindible:":
            actual = "imprescindible"
        elif linea.strip() == "Deseable:":
            actual = "deseable"
        elif linea.strip() == "Fuera de alcance:":
            actual = "fuera"
        elif actual and linea.strip().startswith("- "):
            item = linea.strip()[2:].strip()
            if actual == "imprescindible":
                imprescindibles.append(item)
            elif actual == "deseable":
                deseables.append(item)
            else:
                fuera.append(item)

    return imprescindibles, deseables, fuera


def cargar(ruta: str = RUTA) -> dict[str, Any]:
    """Carga y parsea la ficha. Devuelve un dict con los datos estructurados."""
    texto = Path(ruta).read_text(encoding="utf-8")
    secciones = leer_secciones(texto)

    sec2 = secciones.get(2, ("", ""))[1]
    sec4 = secciones.get(4, ("", ""))[1]
    sec5 = secciones.get(5, ("", ""))[1]

    imprescindibles, deseables, fuera = _extraer_alcance(sec2)

    criterios = re.findall(patron_ca, sec4)  # [(CA, REF, texto), ...]
    hitos = re.findall(patron_h, sec5)  # [(H, horas, desc), ...]

    horas_disponibles = 0.0
    margen = 0.0
    m_horas = re.search(r"Horas disponibles:\s*(\d+(?:[.,]\d+)?)\s*h", sec5)
    m_margen = re.search(r"Margen de imprevistos:\s*(\d+(?:[.,]\d+)?)\s*h", sec5)
    if m_horas:
        horas_disponibles = float(m_horas.group(1).replace(",", "."))
    if m_margen:
        margen = float(m_margen.group(1).replace(",", "."))

    return {
        "secciones": secciones,
        "rfs": _extraer_ids(sec2, "RF"),
        "rnfs": _extraer_ids(sec2, "RNF"),
        "imprescindibles": imprescindibles,
        "deseables": deseables,
        "fuera_de_alcance": fuera,
        "criterios": criterios,
        "hitos": hitos,
        "horas_disponibles": horas_disponibles,
        "margen_imprevistos": margen,
    }
