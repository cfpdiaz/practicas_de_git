"""Matriz de Pruebas del caso modelo (beneficios de RRHH): nueve escenarios.

Cada escenario declara la peticion, lo que se espera y que requisito
o criterio de la ficha cubre. Se ejecuta con ejecutar_matriz.py.
"""

LIMITE = "a" * 500

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "cobertura del seguro de salud",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Qué cubre el seguro de salud?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["seguro de salud"],
            "fuentes": ["docs/beneficios/seguro_salud.md"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "dias libres disponibles",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cuántos días libres tengo?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["15"],
            "fuentes": ["docs/beneficios/dias_libres.md"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "pregunta legitima que el manual no cubre",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "Venden gift cards?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informacion suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-03", "CA-03"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": ""},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta de tipo invalido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": 123},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": LIMITE},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informacion suficiente"],
        },
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "palabra clave con tilde natural (hospitalizacion)",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cubre la hospitalización?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["copago"],
            "fuentes": ["docs/beneficios/seguro_salud.md"],
        },
        "cubre": ["RF-02", "CA-02"],
        "hallazgo": {
            "clasificacion": "defecto",
            "decision": "corregido: recuperar normaliza las tildes de la "
            "pregunta y de las palabras clave con sin_tildes",
        },
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "la palabra seguro con otro sentido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Es seguro el teletrabajo?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informacion suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-03", "CA-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la recuperacion por palabras no "
            "distingue el sentido de seguro",
        },
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "pregunta general sobre beneficios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Qué beneficios tengo?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informacion suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-03", "CA-03"],
        "hallazgo": {
            "clasificacion": "expectativa",
            "decision": "la ficha solo promete responder temas "
            "especificos (RF-01); una pregunta general no tiene "
            "respaldo, se corrige lo esperado, no el servicio",
        },
    },
]
