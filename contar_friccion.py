"""
contar_friccion.py - Cuenta fricciones del diario y valida secciones de README.

Uso:
    python contar_friccion.py
    python contar_friccion.py --readme README.md
"""

from __future__ import annotations

import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DIARIO = Path("docs/diario_de_friccion.md")


def normal(texto: str) -> str:
    """Normaliza texto en NFKD, sin marcas diacríticas y en casefold."""
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_tildes = "".join(
        c for c in descompuesto if not unicodedata.combining(c)
    )
    return sin_tildes.casefold()


def secciones(texto: str) -> dict[str, str]:
    """Divide Markdown por encabezados (#, ##, ###) a {titulo: cuerpo}."""
    partes = re.split(r"^(#{1,3}) +(.+)$", texto, flags=re.M)
    resultado: dict[str, str] = {}
    for i in range(1, len(partes), 3):
        titulo = normal(partes[i + 1].strip())
        cuerpo = partes[i + 2]
        if titulo not in resultado:
            resultado[titulo] = cuerpo
    return resultado


def leer_diario(ruta: Path | str = DIARIO) -> list[str]:
    """Lee la tabla del diario y devuelve Sección de cada fila numerada."""
    filas: list[str] = []
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        celdas = [
            celda.strip()
            for celda in linea.strip().strip("|").split("|")
        ]
        if len(celdas) == 4 and celdas[0].isdigit():
            filas.append(celdas[3])
    return filas


def falta_en(readme: str, seccion: str) -> bool:
    """Indica si una sección del diario falta en el texto de un README."""
    partes = secciones(readme)
    objetivo = normal(seccion)
    if objetivo == "descripcion":
        if not partes:
            return True
        primero = next(iter(partes.values()))
        no_vacias = [
            linea for linea in primero.splitlines() if linea.strip()
        ]
        return len(no_vacias) < 3
    return not any(objetivo in titulo for titulo in partes)


def main(argumentos: list[str]) -> int:
    """Cuenta fricciones por sección y opcionalmente verifica --readme."""
    filas = leer_diario()
    cuentas = Counter(filas)
    ordenados = sorted(cuentas.items(), key=lambda par: (-par[1], par[0]))

    for seccion, n in ordenados:
        print(f"{seccion:<22}{n}")
    print(f"\n{len(filas)} fricciones en {len(cuentas)} secciones")

    if "--readme" not in argumentos:
        return 0

    indice = argumentos.index("--readme")
    if indice + 1 >= len(argumentos):
        print("Falta la ruta del README despues de --readme", file=sys.stderr)
        return 2

    readme = Path(argumentos[indice + 1])
    contenido = readme.read_text(encoding="utf-8")
    faltantes = [s for s, _ in ordenados if falta_en(contenido, s)]
    if faltantes:
        for s in faltantes:
            print(f"FALTA la seccion {s}")
        return 1

    print(f"{readme} tiene las {len(cuentas)} secciones del diario")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
