"""
tests.parciales.test_empaquetar - Pruebas del componente empaquetar.
"""

from __future__ import annotations

from servicio.cadena import empaquetar


def test_empaquetar_devuelve_tupla():
    """Devuelve tupla (texto, fuentes)."""
    texto = "Respuesta de prueba"
    fragmentos = [{"fuente": "a.md", "texto": "A"}, {"fuente": "b.md", "texto": "B"}]
    resultado = empaquetar(texto, fragmentos)
    assert isinstance(resultado, tuple)
    assert len(resultado) == 2
    texto_res, fuentes = resultado
    assert isinstance(texto_res, str)
    assert isinstance(fuentes, list)


def test_empaquetar_no_repite_fuentes():
    """No repite fuentes duplicadas."""
    texto = "Respuesta"
    fragmentos = [
        {"fuente": "a.md", "texto": "A"},
        {"fuente": "a.md", "texto": "A duplicado"},
        {"fuente": "b.md", "texto": "B"},
    ]
    _, fuentes = empaquetar(texto, fragmentos)
    assert fuentes == ["a.md", "b.md"]


def test_empaquetar_lista_vacia():
    """Maneja lista vacía de fragmentos."""
    texto = "Respuesta"
    _, fuentes = empaquetar(texto, [])
    assert fuentes == []


def test_empaquetar_preserva_orden():
    """Preserva orden de aparición de fuentes."""
    texto = "Respuesta"
    fragmentos = [
        {"fuente": "c.md", "texto": "C"},
        {"fuente": "a.md", "texto": "A"},
        {"fuente": "b.md", "texto": "B"},
    ]
    _, fuentes = empaquetar(texto, fragmentos)
    assert fuentes == ["c.md", "a.md", "b.md"]


def test_empaquetar_contrato():
    """Contrato: fuentes es list[str]."""
    _, fuentes = empaquetar("texto", [{"fuente": "a.md", "texto": "A"}])
    assert isinstance(fuentes, list)
    assert all(isinstance(f, str) for f in fuentes)
