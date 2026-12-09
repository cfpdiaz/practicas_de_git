"""
escenarios.py - Escenarios de prueba end-to-end para el Asistente de Beneficios Internos.

Define 12 escenarios (E-01 a E-12) cubriendo 6 categorías obligatorias:
- frecuente (2): consultas habituales sobre temas principales de RRHH
- variante (4): mayúsculas, tildes, plural/sinónimos, espacios sobrantes
- compuesta (1): combina dos temas de RRHH
- fuera de alcance (2): preguntas fuera del dominio -> fuentes vacías
- sin mezcla (1): asegura que no arrastra otro tema (contiene/no_contiene)
- error esperado (2): validaciones 422 (vacío y demasiado largo)

Cada escenario incluye:
- id: identificador único E-01 a E-12
- categoria: una de las 6 categorías
- descripcion: descripción legible
- pregunta: texto de la pregunta
- estado: código HTTP esperado
- contiene: texto que debe aparecer en la respuesta
- fuentes: lista de fuentes esperadas (vacía para fuera de alcance / errores)
- no_contiene: texto que NO debe aparecer (solo para categoría "sin mezcla")
"""

from __future__ import annotations

LARGA = "a" * 600  # 600 caracteres, supera el límite de 500 del esquema Consulta


ESCENARIOS = [
    # ---------------------------------------------------------------------
    # Categoría: frecuente (2 escenarios - consultas habituales de RRHH)
    # ---------------------------------------------------------------------
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "Consulta sobre cobertura de seguro de salud",
        "pregunta": "¿Qué cubre el seguro de salud?",
        "estado": 200,
        "contiene": "seguro_salud.md",
        "fuentes": ["docs/beneficios/seguro_salud.md"],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "Consulta sobre política de teletrabajo",
        "pregunta": "¿Puedo hacer teletrabajo los viernes?",
        "estado": 200,
        "contiene": "teletrabajo",
        "fuentes": ["docs/beneficios/teletrabajo.md"],
    },

    # ---------------------------------------------------------------------
    # Categoría: variante (4 escenarios - variaciones de entrada)
    # ---------------------------------------------------------------------
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "Consulta en mayúsculas (insensibilidad a mayúsculas)",
        "pregunta": "¿QUÉ CUBRE EL SEGURO DE SALUD?",
        "estado": 200,
        "contiene": "seguro_salud.md",
        "fuentes": ["docs/beneficios/seguro_salud.md"],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "Consulta con tildes y plural (insensibilidad a tildes/plurales)",
        "pregunta": "¿Cuántos días libres tengo al año?",
        "estado": 200,
        "contiene": "dias_libres.md",
        "fuentes": ["docs/beneficios/dias_libres.md"],
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "Consulta con plural/sinónimo (teletrabajo/remoto)",
        "pregunta": "¿Puedo trabajar en remoto los lunes?",
        "estado": 200,
        "contiene": "teletrabajo",
        "fuentes": ["docs/beneficios/teletrabajo.md"],
    },
    {
        "id": "E-06",
        "categoria": "variante",
        "descripcion": "Consulta con espacios sobrantes al inicio y final",
        "pregunta": "   ¿Qué cubre el seguro de salud?   ",
        "estado": 200,
        "contiene": "seguro_salud.md",
        "fuentes": ["docs/beneficios/seguro_salud.md"],
    },

    # ---------------------------------------------------------------------
    # Categoría: compuesta (1 escenario - combina dos temas)
    # ---------------------------------------------------------------------
    {
        "id": "E-07",
        "categoria": "compuesta",
        "descripcion": "Consulta que combina dos temas: días libres y teletrabajo",
        "pregunta": "¿Tengo vacaciones y teletrabajo?",
        "estado": 200,
        "contiene": "dias_libres.md",
        "fuentes": ["docs/beneficios/dias_libres.md", "docs/beneficios/teletrabajo.md"],
    },

    # ---------------------------------------------------------------------
    # Categoría: fuera de alcance (2 escenarios -> fuentes vacías)
    # ---------------------------------------------------------------------
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "Pregunta fuera del dominio de RRHH (geografía)",
        "pregunta": "¿Cuál es la capital de Francia?",
        "estado": 200,
        "contiene": "No tengo informacion suficiente",
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "fuera de alcance",
        "descripcion": "Pregunta fuera del dominio de RRHH (tecnología)",
        "pregunta": "¿Cómo configuro un servidor web nginx?",
        "estado": 200,
        "contiene": "No tengo informacion suficiente",
        "fuentes": [],
    },

    # ---------------------------------------------------------------------
    # Categoría: sin mezcla (1 escenario - no arrastra otro tema)
    # ---------------------------------------------------------------------
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "Pregunta sobre seguro de salud NO debe arrastrar info de teletrabajo",
        "pregunta": "¿Qué cubre el seguro de salud?",
        "estado": 200,
        "contiene": "seguro_salud.md",
        "fuentes": ["docs/beneficios/seguro_salud.md"],
        "no_contiene": "teletrabajo.md",
    },

    # ---------------------------------------------------------------------
    # Categoría: error esperado (2 escenarios - validaciones 422)
    # ---------------------------------------------------------------------
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "Pregunta vacía -> 422 (longitud mínima 3)",
        "pregunta": "",
        "estado": 422,
        "contiene": "at least 3 characters",
        "fuentes": [],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "Pregunta demasiado larga (>500 chars) -> 422",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": "at most 500 characters",
        "fuentes": [],
    },

    # ---------------------------------------------------------------------
    # Categoría: variante (E-13: sinónimo de días libres)
    # ---------------------------------------------------------------------
    {
        "id": "E-13",
        "categoria": "variante",
        "descripcion": "Consulta con sinónimo 'licencia' para días libres",
        "pregunta": "¿Tengo licencia por enfermedad?",
        "estado": 200,
        "contiene": "dias_libres.md",
        "fuentes": ["docs/beneficios/dias_libres.md"],
    },

    # ---------------------------------------------------------------------
    # Categoría: control (escenarios de control contra sobreajuste)
    # ---------------------------------------------------------------------
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "Consulta con palabra clave existente 'distancia' para teletrabajo",
        "pregunta": "¿Puedo trabajar a distancia?",
        "estado": 200,
        "contiene": "teletrabajo.md",
        "fuentes": ["docs/beneficios/teletrabajo.md"],
    },
    {
        "id": "E-15",
        "categoria": "control",
        "descripcion": "Consulta con sinónimo nuevo 'incapacidad laboral' sin palabra clave aún",
        "pregunta": "¿Cuánto tiempo de incapacidad laboral tengo?",
        "estado": 200,
        "contiene": "dias_libres.md",
        "fuentes": ["docs/beneficios/dias_libres.md"],
    },
]


if __name__ == "__main__":
    import json
    print(json.dumps(ESCENARIOS, ensure_ascii=False, indent=2))