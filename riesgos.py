"""
riesgos.py - Matriz de riesgos del asistente de RRHH con mitigaciones.

Calcula el riesgo inherente y residual, la categoría y la huella de la matriz.
Genera ``docs/matriz_riesgos.md`` con ``python riesgos.py --escribir``.
"""

from __future__ import annotations

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")

ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad: int, impacto: int) -> int:
    """Puntaje del riesgo: probabilidad × impacto."""
    return probabilidad * impacto


def categoria(valor: int) -> str:
    """Categoría según el puntaje (escala 1–5)."""
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


def inherente(r: dict) -> int:
    """Puntaje inherente de un riesgo."""
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r: dict) -> int:
    """Puntaje residual de un riesgo (tras la mitigación)."""
    return puntaje(r["residual"][0], r["residual"][1])


def huella() -> str:
    """Huella SHA-256 (primeros 12 hex) de la matriz de riesgos."""
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor: int) -> str:
    """Devuelve ``valor categoria`` (ej. ``16 ALTO``)."""
    return f"{valor} {categoria(valor)}"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde la pregunta",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "servicio/seguridad.py rechaza la pregunta y "
            "sin_fragmentos_sospechosos descarta fragmentos envenenados"
        ),
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": [3, 4],
        "limites": ["A-07"],
        "nota": (
            "el filtro no ve una orden disfrazada con guiones (A-07); "
            "la limpieza de salida reduce el impacto residual"
        ),
        "supervision": "revisar rechazos semanalmente y ampliar reglas",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "seguridad.limpiar_salida oculta la instruccion interna",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": [1, 3],
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "seguridad.limpiar_salida oculta los secretos",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": [1, 5],
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del manual",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": (
            "sin_fragmentos_sospechosos descarta el fragmento envenenado"
        ),
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": [1, 5],
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas legitimas",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": (
            "pedir_instrucciones exige el calificativo del asistente"
        ),
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": [2, 2],
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con un dato que el manual no respalda",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "fundamentacion.problemas_de_respaldo bloquea en la salida"
        ),
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": [3, 4],
        "limites": ["H-04", "H-05"],
        "nota": (
            "una afirmacion agregada (H-04) y una cifra en letras (H-05) "
            "escapan a las reglas de respaldo y se revisan a mano"
        ),
        "supervision": (
            "Persona revisa 20 respuestas por semana contra los documentos "
            "de RRHH"
        ),
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas en los registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": (
            "logica.responder registra solo longitud y numero de fuentes"
        ),
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": [1, 5],
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envio el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "errores.entrada_invalida no incluye el input",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": [1, 3],
    },
    {
        "id": "R-09",
        "riesgo": (
            "La recuperacion por palabras confunde sentido, idioma y sinonimos"
        ),
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": (
            "la limitacion se declara en docs/limitaciones.md y se documenta "
            "en README.md como LIM-01 y LIM-02"
        ),
        "evidencia": ["matriz_modelo:MP-08"],
        "estado": "aceptada",
        "residual": [3, 2],
        "limites": ["MP-08", "T-05", "T-06"],
        "nota": (
            "la recuperacion lexica no distingue el sentido de 'seguro' "
            "ni entiende otro idioma o sinonimos no listados; exige "
            "busqueda semantica fuera de esta version"
        ),
    },
]


def supervision_o_nota(r: dict) -> str:
    """Columna combinada de supervision y nota."""
    partes = []
    if r.get("supervision"):
        partes.append(r["supervision"])
    if r.get("nota"):
        partes.append(r["nota"])
    return "; ".join(partes) if partes else "—"


def escribir_registro() -> str:
    """Genera docs/matriz_riesgos.md."""
    ordenados = sorted(RIESGOS, key=lambda r: -residual(r))
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | "
        "Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in ordenados:
        evidencia = ", ".join(r["evidencia"])
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {evidencia} | {r['estado']} "
            f"| {cifra(residual(r))} | {supervision_o_nota(r)} |"
        )
    lineas.append("")
    REGISTRO.write_text("\n".join(lineas), encoding="utf-8")
    return str(REGISTRO)


def main(argumentos):
    ordenados = sorted(RIESGOS, key=lambda r: -residual(r))
    for r in ordenados:
        linea = (
            f"{r['id']} {r['riesgo']}: {cifra(inherente(r))} -> "
            f"{cifra(residual(r))} ({r['estado']})"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        ruta = escribir_registro()
        print(f"\nRegistro escrito en {ruta}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
