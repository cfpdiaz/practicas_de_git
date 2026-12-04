"""
matriz_riesgos.py - Matriz de riesgos cuantificada (probabilidad × impacto).

Actividad Core del Bloque 32. Calcula puntaje, categoría y el indicador "al
límite" para los riesgos reales de ``practicas_de_git`` y documenta el punto de
supervisión humana de cada riesgo ALTO/CRITICO en ``docs/matriz_riesgos.md``.

Categorías: CRITICO >= 15, ALTO >= 9, MEDIO >= 4, BAJO < 4 (escalas 1–5).
"""

from pathlib import Path


def puntaje_riesgo(probabilidad: int, impacto: int) -> int:
    """Puntaje del riesgo: probabilidad × impacto."""
    return probabilidad * impacto


def categoria_riesgo(puntaje: int) -> str:
    """Categoría de riesgo según el puntaje."""
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad: int, impacto: int) -> bool:
    """
    Indica si un riesgo está al límite de su categoría.

    Devuelve True si variar ±1 la probabilidad o el impacto (dentro de [1..5])
    cambia la categoría del riesgo.
    """
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = (
        (probabilidad + 1, impacto),
        (probabilidad - 1, impacto),
        (probabilidad, impacto + 1),
        (probabilidad, impacto - 1),
    )
    for p, i in vecinos:
        if p < 1 or i < 1 or p > 5 or i > 5:
            continue
        if categoria_riesgo(puntaje_riesgo(p, i)) != categoria_actual:
            return True
    return False


# Riesgos reales de practicas_de_git, apuntando al código construido en el repo.
mis_riesgos = [
    {
        "id": "R1",
        "riesgo": "inyeccion indirecta via documentos RAG",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "grafo_supervision.py + core/supervision_humana.py (Bloque 32): "
            "interrupt de LangGraph antes de usar el documento"
        ),
        "punto_de_supervision": "grafo_supervision.py (Bloque 32)",
    },
    {
        "id": "R2",
        "riesgo": "exfiltracion de la API Key a un host no confiable",
        "probabilidad": 4,
        "impacto": 5,
        "mitigacion": "core/config.py (es_url_confiable) + core/api.py (anti-exfiltracion del header Authorization)",
        "punto_de_supervision": "es_url_confiable (core/config.py)",
    },
    {
        "id": "R3",
        "riesgo": "prompt de sistema sin versionar ni auditar",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "registro_prompts.py + prompts/versionado.py (Bloque 31/32): huella SHA-256 y diff",
        "punto_de_supervision": "registro_prompts.py (Bloque 32)",
    },
    {
        "id": "R4",
        "riesgo": "respuesta JSON fuera del contrato (claves o enums invalidos)",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "core/schemas.py (validar_respuesta_api) con reintento/fallback",
        "punto_de_supervision": "validar_respuesta_api (core/schemas.py)",
    },
    {
        "id": "R5",
        "riesgo": "deriva del modelo sin reevaluacion de consistencia",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "docs/decision_personalizacion.md (Bloque 30) + prompts/test_consistencia.py",
    },
    {
        "id": "R6",
        "riesgo": "agotamiento de cuota / rate limit (HTTP 429)",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "core/http_client.py + core/resiliencia.py (Bloque 28): reintentos con backoff",
    },
    {
        "id": "R7",
        "riesgo": "fuga de datos personales (PII) en los logs de auditoria",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "servicio_rag.py (evento) registra solo pregunta_sha256 y pregunta_len, nunca el contenido crudo",
        "punto_de_supervision": "test_gate2.py::test_3_logs_sin_contenido_crudo",
    },
    {
        "id": "R8",
        "riesgo": "respuesta generada sin citar fuente verificable",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "servicio_rag.py (responder) cita [fuente: ...] literal de cada documento recuperado",
    },
]


def _generar_markdown(filas) -> str:
    """Genera docs/matriz_riesgos.md con el punto de supervisión de cada ALTO/CRITICO."""
    destino = Path(__file__).resolve().parent / "docs" / "matriz_riesgos.md"
    destino.parent.mkdir(parents=True, exist_ok=True)

    lineas = [
        "# Matriz de Riesgos Cuantificada (Bloque 32)",
        "",
        "Puntaje = probabilidad × impacto (escala 1–5). Categorías: "
        "`CRITICO >= 15`, `ALTO >= 9`, `MEDIO >= 4`, `BAJO < 4`.",
        "",
        "| ID | Riesgo | P | I | Puntaje | Categoría (Severidad) | Al límite | Mitigación | "
        "Punto de supervisión humana |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for fila in filas:
        id_riesgo = fila.get("id", "?")
        riesgo = fila["riesgo"]
        p = fila["probabilidad"]
        i = fila["impacto"]
        puntaje = fila["puntaje"]
        categoria = fila["categoria"]
        al_limite = "Sí" if fila["al_limite"] else "No"
        mitigacion = fila["mitigacion"]
        punto = fila.get("punto_de_supervision")
        punto_txt = punto if (categoria in ("ALTO", "CRITICO") and punto) else "—"
        lineas.append(
            f"| {id_riesgo} | {riesgo} | {p} | {i} | {puntaje} | {categoria} | {al_limite} "
            f"| {mitigacion} | {punto_txt} |"
        )
    lineas.append("")

    with open(destino, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    return str(destino)


if __name__ == "__main__":
    filas = []
    for r in mis_riesgos:
        p = r["probabilidad"]
        i = r["impacto"]
        puntaje = puntaje_riesgo(p, i)
        categoria = categoria_riesgo(puntaje)
        al_limite = esta_en_el_limite(p, i)
        filas.append(
            {
                **r,
                "puntaje": puntaje,
                "categoria": categoria,
                "al_limite": al_limite,
            }
        )
        marca = " [AL LIMITE]" if al_limite else ""
        print(f"{r['riesgo']}: {p}x{i}={puntaje} -> {categoria}{marca}")

    filas.sort(key=lambda fila: fila["puntaje"], reverse=True)

    print("\nOrdenadas de mayor a menor puntaje:")
    for fila in filas:
        print(f"{fila['puntaje']}: {fila['riesgo']} ({fila['categoria']})")

    print("\nRiesgos al límite (revisar con otra persona):")
    for fila in filas:
        if fila["al_limite"]:
            print(f"revisar con otra persona: {fila['riesgo']}")

    ruta = _generar_markdown(filas)
    print(f"\nMatriz documentada en: {ruta}")
