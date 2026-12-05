"""
servicio.esquemas - Modelos Pydantic v2 del Asistente de Beneficios Internos.

Define los esquemas de entrada y salida de los endpoints. Cada campo lleva
``Field(description=...)`` y los campos de entrada incluyen ``examples=[...]``.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class Consulta(BaseModel):
    """Petición de consulta al asistente de beneficios internos."""

    pregunta: str = Field(
        description="Pregunta en lenguaje natural sobre beneficios internos.",
        examples=[
            "¿Qué cubre el seguro de salud?",
            "¿Cuántos días libres tengo al año?",
            "¿Puedo hacer teletrabajo los viernes?",
        ],
    )


class Respuesta(BaseModel):
    """Respuesta del asistente con el texto y las fuentes documentales."""

    respuesta: str = Field(
        description="Texto de la respuesta; cita [fuente: ...] cuando hay respaldo.",
    )
    fuentes: list[str] = Field(
        description="Fuentes documentales usadas; vacía si no hay respaldo.",
    )
