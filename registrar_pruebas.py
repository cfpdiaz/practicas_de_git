"""
registrar_pruebas.py - Ejecuta la tabla de casos y genera docs/registro_pruebas.md.

Usa ``httpx2`` contra un servidor en ejecución y escribe un registro Markdown
con una fila por caso. Sale con 0 si todos pasan, o 1 en caso contrario.
"""

from __future__ import annotations

import sys
from datetime import date

import httpx2

from casos import CASOS, ejecutar_caso

RUTA = "docs/registro_pruebas.md"
ESTADOS_OBLIGATORIOS = (404, 405, 422)
COLUMNAS = ("Caso", "Descripción", "Petición", "Esperado", "Obtenido", "Resultado")


def verificar_cobertura(casos: list[dict]) -> list[str]:
    """Exige >=3 V-, >=5 I-, y que 404/405/422 aparezcan en los inválidos."""
    errores: list[str] = []
    validos = [c for c in casos if c["id"].startswith("V-")]
    invalidos = [c for c in casos if c["id"].startswith("I-")]

    if len(validos) < 3:
        errores.append(f"se requieren al menos 3 casos V- (hay {len(validos)})")
    if len(invalidos) < 5:
        errores.append(f"se requieren al menos 5 casos I- (hay {len(invalidos)})")

    estados_invalidos = {c["estado"] for c in invalidos}
    for estado in ESTADOS_OBLIGATORIOS:
        if estado not in estados_invalidos:
            errores.append(f"falta el estado {estado} en los casos inválidos")

    return errores


def describir(caso: dict) -> str:
    """Resume método, ruta y cuerpo (truncado a 40 caracteres, ``|`` -> ``/``)."""
    cuerpo = ""
    if "json" in caso:
        cuerpo = str(caso["json"])
    elif "contenido" in caso:
        cuerpo = str(caso["contenido"])
    cuerpo = cuerpo.replace("|", "/")
    if len(cuerpo) > 40:
        cuerpo = cuerpo[:40] + "..."
    return f"{caso['metodo']} {caso['ruta']} {cuerpo}".strip()


def registrar(base_url: str) -> tuple[int, int]:
    """Ejecuta los casos y escribe ``docs/registro_pruebas.md``.

    Devuelve ``(cumplidos, total)``.
    """
    errores = verificar_cobertura(CASOS)
    if errores:
        for error in errores:
            print(f"cobertura insuficiente: {error}")
        sys.exit(1)

    filas: list[tuple[str, str, str, str, str, str]] = []
    cumplidos = 0

    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            if ok:
                cumplidos += 1
            filas.append(
                (
                    caso["id"],
                    caso["descripcion"],
                    describir(caso),
                    str(caso["estado"]),
                    str(estado),
                    "PASA" if ok else "FALLA",
                )
            )

    lineas = [
        "# Registro de pruebas del servicio",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Servicio probado: {base_url} (cliente: httpx2)",
        f"Resultado: {cumplidos} de {len(CASOS)} casos cumplidos",
        "",
        "| " + " | ".join(COLUMNAS) + " |",
        "|" + "---|" * len(COLUMNAS),
    ]
    for caso_id, desc, peticion, esperado, obtenido, resultado in filas:
        lineas.append(
            f"| {caso_id} | {desc} | {peticion} | {esperado} | {obtenido} | {resultado} |"
        )
    lineas.append("")

    with open(RUTA, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))

    return cumplidos, len(filas)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        cumplidos, total = registrar(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")

    print(f"Registro escrito en {RUTA}: {cumplidos} de {total} casos")
    sys.exit(0 if cumplidos == total else 1)
