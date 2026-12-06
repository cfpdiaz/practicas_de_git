"""
servicio.esquemas - Modelos Pydantic v2 del Asistente de Beneficios Internos.

Define los esquemas de entrada, salida y error de los endpoints. Cada campo lleva
``Field(description=...)`` y los campos de entrada incluyen ``examples=[...]``.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    """Petición de consulta al asistente de beneficios internos."""

    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        description="Pregunta en lenguaje natural sobre beneficios internos (de 3 a 500 caracteres).",
        min_length=3,
        max_length=500,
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


class CampoInvalido(BaseModel):
    """Detalle de un campo con error de validación."""

    campo: str = Field(description="Nombre del campo con error de validación.")
    problema: str = Field(description="Descripción del problema detectado en el campo.")


class ErrorRespuesta(BaseModel):
    """Estructura unificada de error devuelta por la API."""

    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Mensaje legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None,
        description="Campos inválidos, cuando aplica (por ejemplo, entrada inválida).",
    )
