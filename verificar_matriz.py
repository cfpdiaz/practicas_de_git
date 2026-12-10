"""Verifica una Matriz de Pruebas (MAT-1 a MAT-6)."""

from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

from ejecutar_matriz import (
    CLASIFICACIONES,
    abrir_cliente,
    cargar,
    ejecutar,
    huella,
    registro_de,
    valor,
)


def _linea(estado, codigo, evidencia):
    texto = f"{estado} {codigo}: {evidencia}"
    print(textwrap.fill(texto, 70, subsequent_indent="      "))


def mat1_estructura(matriz):
    obligatorios = ("id", "tipo", "escenario", "peticion", "esperado", "cubre")
    for e in matriz:
        for campo in obligatorios:
            if campo not in e:
                return False, f"{e.get('id', '?')}: falta {campo}"
    ids = [e["id"] for e in matriz]
    if len(ids) != len(set(ids)):
        return False, "IDs repetidos"
    tipos = {e["tipo"] for e in matriz}
    invalidos = tipos - {"valido", "invalido", "borde"}
    if invalidos:
        return False, f"tipos invalidos: {sorted(invalidos)}"
    if len(matriz) < 4:
        return False, f"menos de 4 escenarios ({len(matriz)})"
    if not ({"valido", "invalido", "borde"} <= tipos):
        return False, f"faltan tipos: {sorted({'valido', 'invalido', 'borde'} - tipos)}"
    return True, f"{len(matriz)} escenarios, {len(tipos)} tipos"


def mat2_esperado(matriz):
    for e in matriz:
        esperado = e.get("esperado", {})
        if "estado" not in esperado:
            return False, f"{e['id']}: esperado sin estado"
        if not esperado.get("contiene") and "fuentes" not in esperado:
            return False, f"{e['id']}: esperado sin contiene ni fuentes"
    return True, "cada esperado tiene estado y contiene o fuentes"


def _imprescindibles(texto):
    idx = texto.find("Imprescindible:")
    if idx == -1:
        return set()
    fin = texto.find("Deseable:", idx)
    if fin == -1:
        fin = texto.find("Fuera de alcance:", idx)
    if fin == -1:
        fin = len(texto)
    return set(re.findall(r"(?:RF|RNF|CA)-\d{2}", texto[idx:fin]))


def mat3_trazabilidad(matriz):
    ruta = Path("docs/ficha_diseno_funcional.md")
    if not ruta.exists():
        return False, "falta docs/ficha_diseno_funcional.md"
    texto = ruta.read_text(encoding="utf-8")
    codigos = set(re.findall(r"\b(?:RF|RNF|CA)-\d{2}\b", texto))
    imprescindibles = _imprescindibles(texto)
    cubiertos = set()
    for e in matriz:
        for c in e["cubre"]:
            if c not in codigos:
                return False, f"{e['id']}: codigo {c} no existe en la ficha"
            cubiertos.add(c)
    faltan = imprescindibles - cubiertos
    if faltan:
        return False, f"imprescindibles sin cubrir: {sorted(faltan)}"
    return True, f"{len(imprescindibles)} imprescindibles cubiertos"


def mat4_registro(matriz, nombre):
    ruta = registro_de(nombre)
    if not ruta.exists():
        return False, f"falta {ruta}"
    texto = ruta.read_text(encoding="utf-8")
    m = re.search(r"Huella de la matriz: ([0-9a-f]{12})", texto)
    if not m:
        return False, "no se encuentra la huella en el registro"
    if m.group(1) != huella(matriz):
        return False, f"huella {m.group(1)} != {huella(matriz)}"
    return True, f"huella {huella(matriz)}"


def mat5_fallas(resultados, matriz):
    por_id = {e["id"]: e for e in matriz}
    fallas = [r for r in resultados if r["resultado"] == "FALLA"]
    for r in fallas:
        e = por_id[r["id"]]
        h = e.get("hallazgo")
        if not h:
            return False, f"{r['id']}: FALLA sin hallazgo"
        if h.get("clasificacion") != "limitacion":
            return False, f"{r['id']}: FALLA sin clasificacion limitacion"
        if len(h.get("decision", "")) < 20:
            return False, f"{r['id']}: decision de hallazgo demasiado corta"
    return True, f"{len(fallas)} limitacion(es) declarada(s)"


def mat6_5xx(resultados):
    for r in resultados:
        if r["estado"] >= 500:
            return False, f"{r['id']}: estado {r['estado']}"
    return True, "sin errores 5xx"


def main(argumentos):
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)
    cliente = abrir_cliente(valor(argumentos, "--url"))
    resultados = ejecutar(cliente, matriz)

    comprobaciones = [
        ("MAT-1", "estructura", mat1_estructura(matriz)),
        ("MAT-2", "esperado claro", mat2_esperado(matriz)),
        ("MAT-3", "trazabilidad", mat3_trazabilidad(matriz)),
        ("MAT-4", "registro vigente", mat4_registro(matriz, nombre)),
        ("MAT-5", "fallas clasificadas", mat5_fallas(resultados, matriz)),
        ("MAT-6", "sin errores 5xx", mat6_5xx(resultados)),
    ]

    cumplidas = 0
    for codigo, nombre_check, (ok, evidencia) in comprobaciones:
        _linea("PASA" if ok else "FALLA", codigo, evidencia)
        if ok:
            cumplidas += 1

    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
