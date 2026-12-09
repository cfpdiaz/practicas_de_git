"""
tests.parciales.test_respaldo - Pruebas de contrato para el componente de respaldo.

Verifica que los modelos (simulado, real, respaldo) cumplan sus contratos
y que la selección de modelo funcione según las 5 reglas.
"""

from __future__ import annotations

from unittest.mock import patch

import pytest

from servicio.respaldo import (
    ModeloNoDisponible,
    ModeloReal,
    ModeloRespaldo,
    elegir_modelo,
)
from servicio.cadena import ModeloSimulado


# ---------------------------------------------------------------------------
# Test 1: Contrato ModeloSimulado
# ---------------------------------------------------------------------------


def test_contrato_modelo_simulado():
    """ModeloSimulado tiene nombre='simulado'."""
    modelo = ModeloSimulado()
    assert modelo.nombre == "simulado"


# ---------------------------------------------------------------------------
# Test 2: Contrato ModeloRespaldo
# ---------------------------------------------------------------------------


def test_contrato_modelo_respaldo():
    """ModeloRespaldo tiene nombre='respaldo'."""
    modelo = ModeloRespaldo()
    assert modelo.nombre == "respaldo"


# ---------------------------------------------------------------------------
# Test 3: Contrato ModeloReal
# ---------------------------------------------------------------------------


def test_contrato_modelo_real():
    """ModeloReal tiene nombre='real'."""
    modelo = ModeloReal()
    assert modelo.nombre == "real"


# ---------------------------------------------------------------------------
# Test 4: elegir_modelo() devuelve ModeloSimulado cuando MODELO=simulado
# ---------------------------------------------------------------------------


def test_elegir_modelo_simulado():
    """Si MODELO=simulado, elegir_modelo() devuelve ModeloSimulado."""
    with patch("servicio.config.modelo_pedido", return_value="simulado"):
        modelo = elegir_modelo()
        assert isinstance(modelo, ModeloSimulado)
        assert modelo.nombre == "simulado"


# ---------------------------------------------------------------------------
# Test 5: elegir_modelo() devuelve ModeloReal cuando MODELO=real y hay API key
# ---------------------------------------------------------------------------


def test_elegir_modelo_real():
    """Si MODELO=real y hay GEMINI_API_KEY, elegir_modelo() devuelve ModeloReal."""
    with patch("servicio.config.modelo_pedido", return_value="real"), \
         patch("servicio.config.modelo_configurado", return_value=True), \
         patch("servicio.respaldo.CLIENTE_INTEGRADO", True):
        modelo = elegir_modelo()
        assert isinstance(modelo, ModeloReal)
        assert modelo.nombre == "real"


# ---------------------------------------------------------------------------
# Test 6: elegir_modelo() devuelve ModeloRespaldo cuando MODELO=real, sin API key, PERMITIR_RESPALDO=1
# ---------------------------------------------------------------------------


def test_elegir_modelo_respaldo():
    """Si MODELO=real, sin API key, PERMITIR_RESPALDO=1, elige ModeloRespaldo."""
    with patch("servicio.config.modelo_pedido", return_value="real"), \
         patch("servicio.config.modelo_configurado", return_value=False), \
         patch("servicio.config.respaldo_permitido", return_value=True):
        modelo = elegir_modelo()
        assert isinstance(modelo, ModeloRespaldo)
        assert modelo.nombre == "respaldo"


# ---------------------------------------------------------------------------
# Test 7: elegir_modelo() lanza ModeloNoDisponible cuando MODELO=real, sin API key, PERMITIR_RESPALDO=0
# ---------------------------------------------------------------------------


def test_elegir_modelo_error_503():
    """Si MODELO=real, sin API key, PERMITIR_RESPALDO=0, lanza ModeloNoDisponible."""
    with patch("servicio.config.modelo_pedido", return_value="real"), \
         patch("servicio.config.modelo_configurado", return_value=False), \
         patch("servicio.config.respaldo_permitido", return_value=False):
        with pytest.raises(ModeloNoDisponible) as exc_info:
            elegir_modelo()

        assert "falta GEMINI_API_KEY" in str(exc_info.value)


# ---------------------------------------------------------------------------
# Test 8: ModeloRespaldo delega a ModeloSimulado
# ---------------------------------------------------------------------------


def test_modelo_respaldo_hereda_generar():
    """ModeloRespaldo genera respuestas como ModeloSimulado."""
    modelo = ModeloRespaldo()
    prompt = "Instruccion: Responde usando todo el contexto.\nContexto:\n- Texto 1\n- Texto 2\n\nPregunta: ¿Pregunta?"
    respuesta = modelo.generar(prompt)
    assert "Texto 1" in respuesta
    assert "Texto 2" in respuesta


# ---------------------------------------------------------------------------
# Test 9: ModeloNoDisponible se propaga correctamente
# ---------------------------------------------------------------------------


def test_modelo_no_disponible_excepcion():
    """ModeloNoDisponible es una Exception y se puede capturar."""
    exc = ModeloNoDisponible("motivo de prueba")
    assert isinstance(exc, Exception)
    assert str(exc) == "motivo de prueba"


# ---------------------------------------------------------------------------
# Test 10: Contrato de elegir_modelo() - siempre devuelve modelo con .nombre
# ---------------------------------------------------------------------------


def test_elegir_modelo_contrato_nombre():
    """elegir_modelo() siempre devuelve un objeto con atributo .nombre str."""
    with patch("servicio.config.modelo_pedido", return_value="simulado"):
        modelo = elegir_modelo()
        assert hasattr(modelo, "nombre")
        assert isinstance(modelo.nombre, str)
        assert len(modelo.nombre) > 0
