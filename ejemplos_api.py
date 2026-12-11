"""
ejemplos_api.py - Ejemplos reales de peticiones a la API del
Asistente de Beneficios Internos.

Cada ejemplo es SOLO una petición (nunca la respuesta escrita a mano).
Las respuestas reales se obtienen ejecutando la petición contra la app
FastAPI con TestClient.
"""

from __future__ import annotations

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "Servicio listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": (
            "Consulta con respaldo en el manual (seguro de salud)"
        ),
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Qué cubre el seguro de salud?"},
    },
    {
        "id": "E-03",
        "titulo": "Consulta legítima fuera del manual (plan dental)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cubre el plan dental?"},
    },
    {
        "id": "E-04",
        "titulo": "Campo faltante (pregunta ausente)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"question": "seguro de salud"},
    },
    {
        "id": "E-05",
        "titulo": "Pregunta demasiado corta (menos de 3 caracteres)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "hi"},
    },
    {
        "id": "E-06",
        "titulo": "Pregunta solo espacios (min_length falla tras strip)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "   "},
    },
    {
        "id": "E-07",
        "titulo": "Pregunta demasiado larga (más de 500 caracteres)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "x" * 501},
    },
    # E-08 y E-09: MODELO=real sin GEMINI_API_KEY -> 503
    {
        "id": "E-08",
        "titulo": "GET /salud con MODELO=real sin GEMINI_API_KEY",
        "metodo": "GET",
        "ruta": "/salud",
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
    {
        "id": "E-09",
        "titulo": "POST /consultas con MODELO=real sin GEMINI_API_KEY",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Qué cubre el seguro de salud?"},
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
]

# Significado de los campos de la respuesta de GET /salud
SALUD_CAMPOS = {
    "estado": "Estado general del servicio ('ok' o 'error').",
    "modelo_activo": (
        "Nombre del modelo que está atendiendo "
        "('simulado', 'respaldo', 'real' o 'ninguno')."
    ),
    "entorno": "Entorno de ejecución ('desarrollo' o 'produccion').",
    "modelo": (
        "Estado de la clave del modelo real "
        "('configurado' o 'sin clave')."
    ),
    "motivo": (
        "Solo presente si estado='error': razón por la que el modelo real "
        "no está disponible."
    ),
}

__all__ = ["EJEMPLOS", "SALUD_CAMPOS"]
