"""
tests.parciales.test_prompt - Pruebas del componente construir_prompt.
"""

from __future__ import annotations

from servicio.cadena import construir_prompt


def test_construir_prompt_con_fragmentos():
    """Prompt incluye contexto y pregunta."""
    fragmentos = [
        {"fuente": "docs/beneficios/seguro_salud.md", "texto": "El seguro cubre consultas."},
        {"fuente": "docs/beneficios/dias_libres.md", "texto": "15 días libres al año."},
    ]
    prompt = construir_prompt("¿Qué cubre el seguro?", fragmentos)
    assert "Contexto:" in prompt
    assert "- El seguro cubre consultas." in prompt
    assert "- 15 días libres al año." in prompt
    assert "Pregunta: ¿Qué cubre el seguro?" in prompt


def test_construir_prompt_varios_fragmentos_uno_por_linea():
    """Cada fragmento en su propia línea con guión."""
    fragmentos = [
        {"fuente": "a.md", "texto": "Texto A"},
        {"fuente": "b.md", "texto": "Texto B"},
        {"fuente": "c.md", "texto": "Texto C"},
    ]
    prompt = construir_prompt("pregunta", fragmentos)
    lineas = prompt.split("\n")
    contexto_lines = [l for l in lineas if l.startswith("- ")]
    assert len(contexto_lines) == 3
    assert contexto_lines[0] == "- Texto A"
    assert contexto_lines[1] == "- Texto B"
    assert contexto_lines[2] == "- Texto C"


def test_construir_prompt_sin_fragmentos():
    """Contexto vacío cuando no hay fragmentos."""
    prompt = construir_prompt("pregunta", [])
    assert "Contexto:" not in prompt
    assert "Pregunta: pregunta" in prompt


def test_contrato_construir_prompt():
    """Contrato: devuelve str."""
    prompt = construir_prompt("pregunta", [{"fuente": "a.md", "texto": "texto"}])
    assert isinstance(prompt, str)
    assert len(prompt) > 0
