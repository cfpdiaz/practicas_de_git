"""Matriz de Pruebas del asistente de beneficios de RRHH: cinco escenarios.

Cuatro escenarios iniciales que cubren los requisitos imprescindibles de la
ficha y un quinto (MP-05) que se agrega al detectar el hueco del recorte de
espacios. Se ejecuta con ejecutar_matriz.py.
"""

LIMITE_MAS = "a" * 501

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "pregunta en mayusculas y con espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "   ¿QUÉ CUBRE EL SEGURO DE SALUD?   "},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["seguro de salud"],
            "fuentes": ["docs/beneficios/seguro_salud.md"],
        },
        "cubre": ["RF-01", "RF-02", "RF-04", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "peticion sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "pregunta de 501 caracteres (uno mas del limite)",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": LIMITE_MAS},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "beneficio fuera del manual (plan odontologico)",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Qué cubre el plan odontológico?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informacion suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-03", "CA-03"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
]
