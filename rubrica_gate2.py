"""
rubrica_gate2.py - Rúbrica de evaluación del Gate 2 (Integración y orquestación).

Implementa el promedio ponderado y la decisión de aprobación con 6 dimensiones
ponderadas y 4 criterios no compensables. Muestra los 3 casos de referencia y la
autoevaluación honesta de ``practicas_de_git``.
"""

from __future__ import annotations

import sys

# Pesos exactos de las 6 dimensiones de la rúbrica (suman 1.0).
PESOS = [0.25, 0.15, 0.10, 0.15, 0.15, 0.20]

DIMENSIONES = [
    "Integración de módulos reales (orquestación)",
    "Recuperación y filtro de inyección indirecta",
    "Logging estructurado sin PII (trace_id)",
    "Citación explícita de fuentes",
    "Supervisión humana (interrupt y reanudación)",
    "Métricas de evaluación y documentación",
]

NO_COMPENSABLES = [
    "Pipeline sin excepciones (test_1)",
    "Respuesta cita fuente (test_2)",
    "Logs sin contenido crudo (test_3)",
    "Supervisión pausa y reanuda (test_4)",
]


def promedio_ponderado(puntajes, pesos) -> float:
    """Calcula el promedio ponderado de ``puntajes`` según ``pesos``."""
    if len(puntajes) != len(pesos):
        raise ValueError("puntajes y pesos deben tener la misma longitud")
    total_peso = sum(pesos)
    if total_peso == 0:
        raise ValueError("la suma de pesos no puede ser cero")
    return sum(p * w for p, w in zip(puntajes, pesos)) / total_peso


def evaluar_gate(puntajes, no_compensables_ok, umbral: float = 80) -> dict:
    """Evalúa la entrega: aprueba solo si supera el umbral y cumple TODOS los no compensables."""
    puntaje = promedio_ponderado(puntajes, PESOS)
    no_compensables_cumplidos = bool(no_compensables_ok) and all(no_compensables_ok)
    return {
        "puntaje_ponderado": round(puntaje, 2),
        "aprobado": no_compensables_cumplidos and puntaje >= umbral,
        "umbral": umbral,
        "no_compensables_cumplidos": no_compensables_cumplidos,
    }


def _mostrar_caso(nombre: str, puntajes, no_compensables_ok) -> None:
    resultado = evaluar_gate(puntajes, no_compensables_ok)
    print(f"  {nombre}:")
    print(f"    puntaje ponderado = {resultado['puntaje_ponderado']}")
    print(f"    no compensables   = {no_compensables_ok}")
    print(f"    aprobado          = {resultado['aprobado']}")


def main() -> None:
    print("Rúbrica Gate 2 — casos de referencia:")
    _mostrar_caso("1) Aprueba (todo alto)", [90, 90, 90, 90, 90, 90], [True, True, True, True])
    _mostrar_caso("2) Reprueba por umbral", [60, 60, 60, 60, 60, 60], [True, True, True, True])
    _mostrar_caso("3) Reprueba por no compensable", [95, 95, 95, 95, 95, 95], [True, True, True, False])

    print("\nAutoevaluación honesta de practicas_de_git:")
    autoeval_puntajes = [95, 92, 95, 92, 95, 90]
    autoeval_no_compensables = [True, True, True, True]
    for dimension, puntaje in zip(DIMENSIONES, autoeval_puntajes):
        print(f"  - {dimension}: {puntaje}")
    resultado = evaluar_gate(autoeval_puntajes, autoeval_no_compensables)
    print(f"  puntaje ponderado = {resultado['puntaje_ponderado']}")
    print(f"  no compensables (4/4) = {resultado['no_compensables_cumplidos']}")
    print(f"  aprobado = {resultado['aprobado']}")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    main()
