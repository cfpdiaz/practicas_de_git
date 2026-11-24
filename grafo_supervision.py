"""
grafo_supervision.py - Punto de supervisión humana para despliegue de prompts.

Grafo de LangGraph que detiene (``interrupt``) el despliegue de una nueva versión
de prompt hasta recibir una decisión humana y, a continuación, activa o rechaza
la versión. Actividad Core del Bloque 32.
"""

from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def proponer(estado: EstadoDespliegue) -> dict:
    return {}


def supervisar(estado: EstadoDespliegue) -> dict:
    decision = interrupt(
        {
            "motivo": "aprobar nueva version de prompt en produccion",
            "huella_propuesta": estado["huella_nueva"],
        }
    )
    return {"aprobado": decision}


def aplicar(estado: EstadoDespliegue) -> dict:
    if estado["aprobado"]:
        print(f"version {estado['huella_nueva']} activada")
    else:
        print(f"version {estado['huella_nueva']} rechazada, se mantiene la anterior")
    return {}


grafo = StateGraph(EstadoDespliegue)
grafo.add_node("proponer", proponer)
grafo.add_node("supervisar", supervisar)
grafo.add_node("aplicar", aplicar)
grafo.add_edge(START, "proponer")
grafo.add_edge("proponer", "supervisar")
grafo.add_edge("supervisar", "aplicar")
grafo.add_edge("aplicar", END)

app_despliegue = grafo.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    from registro_prompts import RegistroDePrompts, PROMPT_ANTERIOR, PROMPT_ACTUAL

    registro = RegistroDePrompts()
    registro.registrar("clasificador_incidente", PROMPT_ANTERIOR, "AI Governance Architect", "base")
    registro.registrar("clasificador_incidente", PROMPT_ACTUAL, "AI Governance Architect", "endurecido")
    huella_nueva = registro.ultima("clasificador_incidente")["huella"]

    # Camino 1: aprobar la nueva versión.
    config = {"configurable": {"thread_id": "mi-despliegue-1"}}
    resultado = app_despliegue.invoke({"huella_nueva": huella_nueva}, config)
    print("interrumpido:", "__interrupt__" in resultado)
    print("valor del interrupt:", app_despliegue.get_state(config).interrupts[0].value)
    reanudado = app_despliegue.invoke(Command(resume=True), config)
    print(
        "aprobado:", reanudado.get("aprobado"),
        "| __interrupt__ presente:", "__interrupt__" in reanudado,
    )

    # Camino 2: rechazar la nueva versión.
    config2 = {"configurable": {"thread_id": "mi-despliegue-2"}}
    app_despliegue.invoke({"huella_nueva": huella_nueva}, config2)
    rechazado = app_despliegue.invoke(Command(resume=False), config2)
    print("aprobado (rechazo):", rechazado.get("aprobado"))
