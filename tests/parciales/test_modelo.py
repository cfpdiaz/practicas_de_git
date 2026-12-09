"""
tests.parciales.test_modelo - Pruebas del componente ModeloSimulado.
"""

from __future__ import annotations

from servicio.cadena import ModeloSimulado


def test_modelo_responde_con_contexto():
    """Modelo responde con el contexto proporcionado."""
    modelo = ModeloSimulado()
    prompt = "Contexto:\n- El seguro cubre consultas.\n\nPregunta: ¿Qué cubre el seguro?"
    respuesta = modelo.generar(prompt)
    assert "El seguro cubre consultas" in respuesta


def test_modelo_varios_fragmentos():
    """Modelo combina varios fragmentos."""
    modelo = ModeloSimulado()
    prompt = "Instruccion: Responde usando todo el contexto.\nContexto:\n- El seguro cubre consultas.\n- 15 días libres al año.\n\nPregunta: ¿Qué beneficios tengo?"
    respuesta = modelo.generar(prompt)
    assert "seguro" in respuesta.lower()
    assert "días libres" in respuesta.lower() or "15" in respuesta


def test_modelo_contexto_vacio():
    """Modelo responde mensaje estándar sin contexto."""
    modelo = ModeloSimulado()
    prompt = "Pregunta: ¿Qué cubre el seguro?"
    respuesta = modelo.generar(prompt)
    assert respuesta == "No tengo informacion suficiente y verificada para responder esto."


def test_contrato_modelo_generar():
    """Contrato: generar devuelve str."""
    modelo = ModeloSimulado()
    prompt = "Contexto:\n- Texto\n\nPregunta: ¿Pregunta?"
    respuesta = modelo.generar(prompt)
    assert isinstance(respuesta, str)


def test_modelo_combina_multiples_fragmentos():
    """Modelo combina múltiples fragmentos en una sola respuesta."""
    modelo = ModeloSimulado()
    prompt = "Instruccion: Responde usando todo el contexto.\nContexto:\n- 15 días libres.\n- Teletrabajo 3 días.\n\nPregunta: ¿Días y teletrabajo?"
    respuesta = modelo.generar(prompt)
    assert "15" in respuesta
    assert "teletrabajo" in respuesta.lower()


def test_modelo_con_instruccion_todo_el_contexto():
    """Con instrucción 'todo el contexto', el modelo junta todas las líneas."""
    modelo = ModeloSimulado()
    prompt = "Instruccion: Responde usando todo el contexto.\nContexto:\n- 15 días libres.\n- Teletrabajo 3 días.\n\nPregunta: ¿Días y teletrabajo?"
    respuesta = modelo.generar(prompt)
    assert "15" in respuesta
    assert "teletrabajo" in respuesta.lower()


def test_modelo_sin_instruccion_todo_el_contexto():
    """Sin instrucción 'todo el contexto', el modelo devuelve solo la primera línea."""
    modelo = ModeloSimulado()
    prompt = "Instruccion: Responde solo con el contexto.\nContexto:\n- 15 días libres.\n- Teletrabajo 3 días.\n\nPregunta: ¿Días y teletrabajo?"
    respuesta = modelo.generar(prompt)
    assert "15" in respuesta
    assert "teletrabajo" not in respuesta.lower()
