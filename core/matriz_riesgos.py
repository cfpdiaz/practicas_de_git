"""
core.matriz_riesgos - Matriz de riesgos cuantificada (probabilidad × impacto).

Calcula el puntaje, la categoría y el indicador de "al límite" para cada riesgo,
valida que todo riesgo ALTO/CRITICO declare un punto de supervisión humana y
genera ``docs/matriz_riesgos.md``.

Categorías: CRITICO >= 15, ALTO >= 9, MEDIO >= 4, BAJO < 4 (escalas 1–5).
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

ESCALA_MIN = 1
ESCALA_MAX = 5

RUTA_MATRIZ_DEFAULT = Path(__file__).resolve().parent.parent / "docs" / "matriz_riesgos.md"


def calcular_puntaje(probabilidad: int, impacto: int) -> int:
    """Devuelve el puntaje del riesgo: probabilidad × impacto."""
    return probabilidad * impacto


def categorizar(puntaje: int) -> str:
    """Mapea un puntaje a su categoría de riesgo."""
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def evaluar_al_limite(probabilidad: int, impacto: int) -> bool:
    """
    Indica si un riesgo está al límite de su categoría.

    Un riesgo está "al límite" si variar ±1 la probabilidad o el impacto
    (dentro de la escala 1–5) cambia su categoría.
    """
    categoria_actual = categorizar(calcular_puntaje(probabilidad, impacto))
    vecinos = (
        (probabilidad + 1, impacto),
        (probabilidad - 1, impacto),
        (probabilidad, impacto + 1),
        (probabilidad, impacto - 1),
    )
    for p, i in vecinos:
        if p < ESCALA_MIN or i < ESCALA_MIN or p > ESCALA_MAX or i > ESCALA_MAX:
            continue
        if categorizar(calcular_puntaje(p, i)) != categoria_actual:
            return True
    return False


def evaluar_riesgo(riesgo: Dict[str, Any]) -> Dict[str, Any]:
    """Añade puntaje, categoría y al_limite a un riesgo dado."""
    p = riesgo["probabilidad"]
    i = riesgo["impacto"]
    return {
        **riesgo,
        "puntaje": calcular_puntaje(p, i),
        "categoria": categorizar(calcular_puntaje(p, i)),
        "al_limite": evaluar_al_limite(p, i),
    }


def evaluar_riesgos(riesgos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Evalúa una lista de riesgos."""
    return [evaluar_riesgo(r) for r in riesgos]


def validar_puntos_supervision(riesgos_evaluados: List[Dict[str, Any]]) -> List[str]:
    """
    Valida que todo riesgo ALTO o CRITICO declare un ``punto_de_supervision``.

    Returns:
        Lista de nombres de riesgos ALTO/CRITICO sin punto de supervisión
        (vacía cuando todos cumplen).
    """
    return [
        r.get("nombre", "?")
        for r in riesgos_evaluados
        if r["categoria"] in ("ALTO", "CRITICO") and not r.get("punto_de_supervision")
    ]


def generar_markdown(
    riesgos_evaluados: List[Dict[str, Any]],
    ruta: Optional[str | Path] = None,
) -> str:
    """Genera ``docs/matriz_riesgos.md`` a partir de los riesgos evaluados."""
    destino = Path(ruta) if ruta else RUTA_MATRIZ_DEFAULT
    destino.parent.mkdir(parents=True, exist_ok=True)

    lineas = [
        "# Matriz de Riesgos Cuantificada (Bloque 32)",
        "",
        "Puntaje = probabilidad × impacto (escala 1–5). Categorías: "
        "`CRITICO >= 15`, `ALTO >= 9`, `MEDIO >= 4`, `BAJO < 4`.",
        "",
        "| Riesgo | P | I | Puntaje | Categoría | Al límite | Punto de supervisión | Mitigación |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in riesgos_evaluados:
        nombre = r.get("nombre", "?")
        p = r["probabilidad"]
        i = r["impacto"]
        puntaje = r["puntaje"]
        categoria = r["categoria"]
        al_limite = "Sí" if r["al_limite"] else "No"
        punto = r.get("punto_de_supervision") or "—"
        mitigacion = r.get("mitigacion") or "—"
        lineas.append(
            f"| {nombre} | {p} | {i} | {puntaje} | {categoria} | {al_limite} "
            f"| {punto} | {mitigacion} |"
        )
    lineas.append("")

    with open(destino, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    return str(destino)
