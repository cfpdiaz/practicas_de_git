"""
tests.parciales.test_contratos - Pruebas de contrato para la cadena de procesamiento.

Verifica que los contratos de tipos se cumplen y que las guardias
rechazan correctamente los valores inválidos.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from servicio.cadena import ejecutar
from servicio.contratos import ContratoIncumplido, Fragmento, exigir
from servicio.errores import ContratoIncumplido as ContratoIncumplidoErrores


def test_contrato_fragmento_valido():
    """Un fragmento válido cumple el contrato."""
    fragmento = {"fuente": "docs/beneficios/seguro_salud.md", "texto": "El seguro cubre consultas."}
    exigir(list[Fragmento], [fragmento], "recuperar")  # No debe lanzar


# ---------------------------------------------------------------------------
# Test 1: Un fragmento correcto cumple el contrato
# ---------------------------------------------------------------------------


def test_un_fragmento_correcto_cumple_el_contrato():
    """Un fragmento con 'fuente' y 'texto' pasa la validación."""
    fragmento = {"fuente": "docs/beneficios/seguro_salud.md", "texto": "El seguro cubre consultas."}
    exigir(list[Fragmento], [fragmento], "recuperar")  # No debe lanzar


def test_un_campo_con_otro_nombre_nombra_al_componente():
    """Un campo con nombre incorrecto ('contenido' en lugar de 'texto') nombra al componente y el problema."""
    fragmento_invalido = {"fuente": "docs/beneficios/seguro_salud.md", "contenido": "El seguro cubre consultas."}

    with pytest.raises(Exception) as exc_info:
        exigir(list[Fragmento], [fragmento_invalido], "recuperar")

    # Verificar que el error menciona el componente y el problema
    error_msg = str(exc_info.value)
    assert "recuperar no cumple su contrato" in error_msg
    assert "0.texto: Field required" in error_msg
    assert "0.contenido: Extra inputs are not permitted" in error_msg


def test_el_mensaje_no_incluye_el_contenido_recibido():
    """El mensaje de error no incluye el contenido sensible recibido."""
    fragmento_invalido = {"fuente": "docs/beneficios/seguro_salud.md", "contenido": "SECRETO"}

    with pytest.raises(Exception) as exc_info:
        exigir(list[Fragmento], [fragmento_invalido], "recuperar")

    error_msg = str(exc_info.value)
    assert "SECRETO" not in error_msg
    assert "contenido" in error_msg  # El nombre del campo sí aparece


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    """La cadena rechaza un recuperador que devuelve campos incorrectos."""
    # Monkeypatch para simular un recuperador que devuelve "contenido" en lugar de "texto"
    import servicio.cadena as cadena_mod

    def recuperar_con_defecto(pregunta: str):
        return [{"fuente": "docs/beneficios/seguro_salud.md", "contenido": "El seguro cubre consultas."}]

    monkeypatch.setattr(cadena_mod, "recuperar", recuperar_con_defecto)

    with pytest.raises(Exception) as exc_info:
        ejecutar("¿Qué cubre el seguro de salud?")

    error_msg = str(exc_info.value)
    assert "recuperar no cumple su contrato" in str(exc_info.value)
    assert "0.texto: Field required" in error_msg
    assert "0.contenido: Extra inputs are not permitted" in error_msg


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    """La cadena rechaza un modelo que devuelve dict en lugar de str."""
    # Crear un modelo doble que devuelve dict
    class ModeloDict:
        def generar(self, prompt: str):
            return {"respuesta": "texto"}

    with pytest.raises(Exception) as exc_info:
        ejecutar("¿Qué cubre el seguro de salud?", modelo=ModeloDict())

    error_msg = str(exc_info.value)
    assert "generar no cumple su contrato" in error_msg
    assert "str" in str(exc_info.value).lower() or "str" in str(exc_info.value)
