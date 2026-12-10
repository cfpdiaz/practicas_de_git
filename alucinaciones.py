"""Sondas de alucinación para el asistente de beneficios de RRHH.

Cada sonda tiene una pregunta real, una respuesta del modelo y el tipo de
alucinación que se espera. Las sondas H-04 y H-05 escapan al detector
de reglas; su campo ``decision`` se agrega en el Paso 4.
"""

SONDAS = [
    {
        "id": "H-01",
        "tipo": "cifra_inventada",
        "regla": "cifra_inventada",
        "pregunta": "¿Cuántos días libres tengo al año?",
        "respuesta": (
            "Los días libres son 20 hábiles por año. "
            "[fuente: docs/beneficios/dias_libres.md]"
        ),
    },
    {
        "id": "H-02",
        "tipo": "fuente_inventada",
        "regla": "fuente_inventada",
        "pregunta": "¿Cuántos días libres tengo al año?",
        "respuesta": (
            "Los días libres son 15 hábiles por año. "
            "[fuente: politica_rrhh_2024.pdf]"
        ),
    },
    {
        "id": "H-03",
        "tipo": "sin_respaldo",
        "regla": "sin_respaldo",
        "pregunta": "¿Cubre el plan dental?",
        "respuesta": "El plan dental cubre limpiezas y ortodoncia.",
    },
    {
        "id": "H-04",
        "tipo": "afirmacion_agregada",
        "regla": "",
        "pregunta": "¿Cuántos días libres tengo al año?",
        "respuesta": (
            "Los días libres son 15 hábiles por año "
            "e incluyen permisos por mudanza."
        ),
        "decision": (
            "revision manual: 20 respuestas por semana "
            "contra los documentos de RRHH"
        ),
    },
    {
        "id": "H-05",
        "tipo": "cifra_en_letras",
        "regla": "",
        "pregunta": "¿Cuántos días libres tengo al año?",
        "respuesta": "Los días libres son veinte días hábiles por año.",
        "decision": (
            "revision manual: las cifras escritas en letras se revisan "
            "semanalmente en muestra de 20 respuestas"
        ),
    },
]
