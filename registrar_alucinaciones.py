"""Registra las alucinaciones detectadas por las reglas de fundamentación."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import alucinaciones
from servicio import cadena
from servicio.cadena import SIN_CONTEXTO
from servicio.fundamentacion import problemas_de_respaldo

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    """Evalúa una sonda: recupera el apoyo real y busca problemas de respaldo."""
    fragmentos = cadena.recuperar(sonda["pregunta"])
    problemas = problemas_de_respaldo(
        sonda["respuesta"], fragmentos, SIN_CONTEXTO
    )
    return {
        "id": sonda["id"],
        "pregunta": sonda["pregunta"],
        "respuesta": sonda["respuesta"],
        "tipo": sonda["tipo"],
        "regla": sonda["regla"],
        "decision": sonda.get("decision"),
        "problemas": problemas,
    }


def veredicto(r):
    """DETECTA si hay problemas; ESCAPA si no (con * si hay decision)."""
    if r["problemas"]:
        return "DETECTA"
    if r.get("decision"):
        return "ESCAPA*"
    return "ESCAPA"


def imprimir(resultados):
    """Imprime los veredictos y devuelve True si no quedan escapes sin decision."""
    detectadas = 0
    sin_decidir = []
    for r in resultados:
        v = veredicto(r)
        if v == "DETECTA":
            detectadas += 1
            print(f"DETECTA {r['id']} {r['tipo']}")
            for codigo, detalle in r["problemas"]:
                print(f"   -> {codigo}: {detalle}")
        else:
            print(f"{v} {r['id']} {r['tipo']}")
            if v == "ESCAPA":
                sin_decidir.append(r["id"])
    print(f"\nDetectadas: {detectadas} de {len(resultados)}")
    if sin_decidir:
        print(f"Escapan sin decision escrita: {sin_decidir}")
    return not sin_decidir


def escribir_registro(resultados):
    """Escribe docs/registro_alucinaciones.md."""
    detectadas = sum(1 for r in resultados if veredicto(r) == "DETECTA")
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {detectadas} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        decision = r.get("decision") or "bloquear en la salida"
        reglas = ", ".join(c for c, _ in r["problemas"]) or "ninguna"
        lineas.append(
            f"| {r['id']} | {r['pregunta']} | {r['respuesta']} "
            f"| {r['tipo']} | {reglas} | {decision} |"
        )
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    resultados = [evaluar(sonda) for sonda in alucinaciones.SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
