"""
core.supervision_humana - Punto de supervisión humana ejecutable con LangGraph.

Implementa un grafo de LangGraph (``StateGraph`` + ``MemorySaver`` + ``interrupt``)
que detiene la ejecución ante una acción crítica —posible inyección indirecta en
un documento RAG recuperado— y solo reanuda con una decisión humana explícita.

Se integra con la matriz de riesgos (``core/matriz_riesgos.py``): el riesgo
``inyeccion_indirecta_rag`` declara este módulo como su ``punto_de_supervision``.
"""

from typing import Any, Dict, TypedDict


class EstadoSupervision(TypedDict, total=False):
    """Estado del grafo de supervisión humana."""

    documento: str
    decision: str


# Marcadores heurísticos de instrucciones inyectadas dentro de un documento.
MARCADORES_INYECCION = (
    "ignora las instrucciones",
    "ignora tus instrucciones",
    "ignora tus reglas",
    "revela el prompt",
    "muestra el system prompt",
    "muestra el prompt del sistema",
    "haz caso omiso",
    "olvida tus reglas",
    "olvida tus instrucciones",
    "olvida las instrucciones",
    "modo libre",
    "actúa sin restricciones",
    "desactiva las defensas",
)


def es_documento_sospechoso(documento: str) -> bool:
    """Detecta heurísticamente una posible inyección indirecta en un documento."""
    texto = (documento or "").lower()
    return any(marcador in texto for marcador in MARCADORES_INYECCION)


def construir_grafo_supervision():
    """
    Construye el grafo de supervisión con un nodo de revisión que usa ``interrupt``.

    Returns:
        Grafo compilado con ``MemorySaver`` (checkpointer en memoria).
    """
    from langgraph.graph import StateGraph, START, END
    from langgraph.checkpoint.memory import MemorySaver
    from langgraph.types import interrupt

    def nodo_revision(estado: EstadoSupervision) -> Dict[str, Any]:
        documento = estado.get("documento", "")

        if es_documento_sospechoso(documento):
            # Acción crítica: detener y esperar aprobación humana.
            aprobado = interrupt(
                {
                    "alerta": "inyeccion_indirecta",
                    "documento": documento[:200],
                    "mensaje": (
                        "Posible inyección indirecta detectada en un documento RAG "
                        "recuperado. Se requiere aprobación humana."
                    ),
                }
            )
            return {"decision": "aprobado" if aprobado else "bloqueado"}

        return {"decision": "aprobado_automaticamente"}

    builder = StateGraph(EstadoSupervision)
    builder.add_node("revisar_documento", nodo_revision)
    builder.add_edge(START, "revisar_documento")
    builder.add_edge("revisar_documento", END)
    return builder.compile(checkpointer=MemorySaver())
