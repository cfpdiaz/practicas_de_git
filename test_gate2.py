"""
test_gate2.py - Pruebas del Gate 2 (Integración y orquestación).

Mantiene las 4 funciones de prueba de la rúbrica, adaptadas a los módulos reales
de ``practicas_de_git``:

- ``ejecutar_servicio`` usa ``cargar_indice`` + ``responder`` de ``servicio_rag``.
- ``crear_supervision`` usa ``app_despliegue`` de ``grafo_supervision`` y la
  huella real de ``registro_prompts``.
"""

from __future__ import annotations

import logging

import pytest
from langgraph.types import Command

# ---------------------------------------------------------------------------
# ADAPTA ESTA SECCION
# ---------------------------------------------------------------------------
from servicio_rag import cargar_indice, responder
from grafo_supervision import app_despliegue
from registro_prompts import PROMPT_ANTERIOR, PROMPT_ACTUAL, RegistroDePrompts

CORREO = "ana.perez@example.com"
PREGUNTA = "¿Cómo maneja el proyecto los reintentos y errores de red?"


def ejecutar_servicio(pregunta: str) -> tuple[str, list[str]]:
    """Ejecuta el servicio RAG real y retorna (respuesta, fuentes)."""
    vectorstore, estado_indice = cargar_indice()
    resultado = responder(pregunta, vectorstore, estado_indice)
    return resultado["respuesta"], resultado["fuentes"]


def crear_supervision() -> tuple:
    """Crea el grafo de supervisión real con la huella de la última versión."""
    registro = RegistroDePrompts()
    registro.registrar("clasificador_incidente", PROMPT_ANTERIOR, "AI Governance Architect", "base")
    registro.registrar("clasificador_incidente", PROMPT_ACTUAL, "AI Governance Architect", "endurecido")
    huella = registro.ultima("clasificador_incidente")["huella"]
    return app_despliegue, {"huella_nueva": huella, "aprobado": False}


# ---------------------------------------------------------------------------
# Pruebas de la rúbrica
# ---------------------------------------------------------------------------

def test_1_pipeline_sin_excepciones() -> None:
    """El pipeline RAG completo se ejecuta sin excepciones y produce respuesta."""
    respuesta, fuentes = ejecutar_servicio(PREGUNTA)
    assert respuesta
    assert fuentes


def test_2_respuesta_cita_fuente() -> None:
    """La respuesta cita literalmente la(s) fuente(s) recuperada(s)."""
    respuesta, fuentes = ejecutar_servicio(PREGUNTA)
    assert fuentes
    assert any(f"[fuente: {fuente}]" in respuesta for fuente in fuentes)


def test_3_logs_sin_contenido_crudo(caplog: pytest.LogCaptureFixture) -> None:
    """Los logs NO contienen el correo ni el texto crudo de la pregunta."""
    pregunta_sensible = f"{CORREO} {PREGUNTA}"
    with caplog.at_level(logging.INFO, logger="servicio_rag"):
        ejecutar_servicio(pregunta_sensible)

    registros = [r for r in caplog.records if r.name == "servicio_rag"]
    assert registros, "no se capturaron registros del servicio_rag"
    for registro in registros:
        assert CORREO not in registro.getMessage()
        assert PREGUNTA not in registro.getMessage()


def test_4_supervision_pausa_y_reanuda() -> None:
    """La supervisión humana se pausa (interrupt) y se reanuda aprobando."""
    grafo, estado = crear_supervision()
    config = {"configurable": {"thread_id": "test-gate2-supervision"}}

    primera = grafo.invoke(estado, config)
    assert "__interrupt__" in primera

    reanudada = grafo.invoke(Command(resume=True), config)
    assert "__interrupt__" not in reanudada
    assert reanudada["aprobado"] is True
