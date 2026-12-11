"""
transferencia.py - Datos de la prueba cruzada de transferencia (Bloque 45).

Guarda la meta, las pasadas realizadas y las observaciones de la prueba
cruzada de transferencia del Asistente de Beneficios Internos. Solo datos
puros: los generadores y verificadores los importan.
"""

from __future__ import annotations

LECTOR = "companero de curso (Windows 11)"

META = {"minutos": 30, "preguntas": 0}

CAUSAS = ("documentacion", "entorno", "expectativa", "producto")

ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {"pasada": 1, "minutos": 34, "preguntas": 2, "llego": True},
    {"pasada": 2, "minutos": 19, "preguntas": 0, "llego": True},
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "pregunto": True,
        "causa": "documentacion",
        "estado": "resuelta",
        "descripcion": (
            "Consulto por un tema no cubierto (ej. estacionamiento o bono "
            "anual) y no sabia que existia una tabla de beneficios cubiertos."
        ),
        "arreglo": (
            "Tabla de beneficios cubiertos en docs/api.md y mencion en "
            "README.md."
        ),
        "verificacion": ("docs/api.md", "Beneficios cubiertos"),
    },
    {
        "id": "T-02",
        "pasada": 1,
        "pregunto": False,
        "causa": "documentacion",
        "estado": "resuelta",
        "descripcion": (
            "No entendio la diferencia entre 'modelo' y 'modelo_activo' en "
            "/salud."
        ),
        "arreglo": "Tabla con el significado de los campos de /salud.",
        "verificacion": ("docs/api.md", "Campos de la respuesta"),
    },
    {
        "id": "T-03",
        "pasada": 1,
        "pregunto": False,
        "causa": "entorno",
        "estado": "resuelta",
        "descripcion": (
            "En Windows PowerShell, curl no acepto el cuerpo JSON entre "
            "comillas simples."
        ),
        "arreglo": (
            "Ejemplo en Python de una linea junto a cada curl y nota en "
            "README.md."
        ),
        "verificacion": ("docs/api.md", "En Windows PowerShell"),
    },
    {
        "id": "T-04",
        "pasada": 1,
        "pregunto": True,
        "causa": "documentacion",
        "estado": "resuelta",
        "descripcion": (
            "Arranco con MODELO=real sin GEMINI_API_KEY, recibio 503 y ese "
            "estado no figuraba en la documentacion de respuestas."
        ),
        "arreglo": (
            "Declarar 503 en /salud y /consultas con los ejemplos E-08 y "
            "E-09."
        ),
        "verificacion": ("docs/api.md", "E-08"),
    },
    {
        "id": "T-05",
        "pasada": 1,
        "pregunto": False,
        "causa": "producto",
        "estado": "declarada",
        "descripcion": (
            "Pregunto en ingles (ej. 'health insurance' o 'vacation "
            "policy') y el servicio no responde fuera del manual."
        ),
        "pregunta": "health insurance",
        "ref": "LIM-02",
        "verificacion": None,
    },
    {
        "id": "T-06",
        "pasada": 1,
        "pregunto": False,
        "causa": "producto",
        "estado": "declarada",
        "descripcion": (
            "Pregunto en espanol con un sinonimo real que el recuperador "
            "no reconoce (verificado contra el lexico de claves)."
        ),
        "pregunta": "¿Cuántos permisos tengo al año?",
        "ref": "LIM-02",
        "verificacion": None,
    },
]

__all__ = ["LECTOR", "META", "CAUSAS", "ESTADOS", "PASADAS", "OBSERVACIONES"]
