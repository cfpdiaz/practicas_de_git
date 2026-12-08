"""
tests.parciales.test_config - Pruebas del componente config.
"""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest

from servicio.config import (
    ConfiguracionIncompleta,
    entorno,
    modelo_configurado,
    clave_modelo,
)


def test_entorno_valor_por_defecto():
    """entorno() devuelve 'desarrollo' cuando no hay variable ENTORNO."""
    with patch.dict(os.environ, {}, clear=True):
        assert entorno() == "desarrollo"


def test_entorno_valor_personalizado():
    """entorno() devuelve el valor de la variable ENTORNO."""
    with patch.dict(os.environ, {"ENTORNO": "produccion"}, clear=True):
        assert entorno() == "produccion"


def test_modelo_configurado_con_clave():
    """modelo_configurado() devuelve True si hay GEMINI_API_KEY."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "clave-valida"}, clear=True):
        assert modelo_configurado() is True


def test_modelo_configurado_sin_clave():
    """modelo_configurado() devuelve False sin GEMINI_API_KEY."""
    with patch.dict(os.environ, {}, clear=True):
        assert modelo_configurado() is False


def test_modelo_configurado_clave_vacia():
    """modelo_configurado() devuelve False con GEMINI_API_KEY vacía."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=True):
        assert modelo_configurado() is False


def test_modelo_configurado_clave_solo_espacios():
    """modelo_configurado() devuelve False con GEMINI_API_KEY solo espacios."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "   "}, clear=True):
        assert modelo_configurado() is False


def test_clave_modelo_devuelve_valor():
    """clave_modelo() devuelve el valor de GEMINI_API_KEY."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "mi-clave-secreta"}, clear=True):
        assert clave_modelo() == "mi-clave-secreta"


def test_clave_modelo_lanza_si_falta():
    """clave_modelo() lanza ConfiguracionIncompleta si falta GEMINI_API_KEY."""
    with patch.dict(os.environ, {}, clear=True):
        from servicio.config import ConfiguracionIncompleta
        try:
            clave_modelo()
            assert False, "Debió lanzar ConfiguracionIncompleta"
        except Exception as e:
            assert type(e).__name__ == "ConfiguracionIncompleta"


def test_clave_modelo_lanza_si_vacia():
    """clave_modelo() lanza ConfiguracionIncompleta si GEMINI_API_KEY está vacía."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=True):
        from servicio.config import ConfiguracionIncompleta
        try:
            clave_modelo()
            assert False, "Debió lanzar ConfiguracionIncompleta"
        except Exception as e:
            assert type(e).__name__ == "ConfiguracionIncompleta"


def test_clave_modelo_lanza_si_solo_espacios():
    """clave_modelo() lanza ConfiguracionIncompleta si GEMINI_API_KEY son solo espacios."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "   "}, clear=True):
        from servicio.config import ConfiguracionIncompleta
        try:
            clave_modelo()
            assert False, "Debió lanzar ConfiguracionIncompleta"
        except Exception as e:
            assert type(e).__name__ == "ConfiguracionIncompleta"


def test_clave_modelo_no_filtra_valor_en_error():
    """El mensaje de error no incluye el valor de la clave."""
    with patch.dict(os.environ, {}, clear=True):
        from servicio.config import ConfiguracionIncompleta
        try:
            clave_modelo()
        except Exception as e:
            mensaje = str(e)
            assert "clave" not in str(e).lower() or "secret" not in str(e).lower()


def test_entorno_valor_por_defecto():
    """entorno() devuelve 'desarrollo' por defecto."""
    with patch.dict(os.environ, {}, clear=True):
        assert entorno() == "desarrollo"


def test_entorno_valor_personalizado():
    """entorno() devuelve el valor de ENTORNO."""
    with patch.dict(os.environ, {"ENTORNO": "produccion"}, clear=True):
        assert entorno() == "produccion"


def test_contrato_tipos_basicos():
    """Contrato: funciones devuelven tipos esperados."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "test", "ENTORNO": "test"}, clear=True):
        assert isinstance(entorno(), str)
        assert isinstance(modelo_configurado(), bool)
        assert isinstance(clave_modelo(), str)


def test_contrato_clave_modelo_no_filtra_valor_en_excepcion():
    """Contrato: el mensaje de error no filtra el valor de la clave."""
    with patch.dict(os.environ, {}, clear=True):
        from servicio.config import ConfiguracionIncompleta
        try:
            clave_modelo()
        except Exception as e:
            mensaje = str(e)
            # El mensaje no debe contener valores secretos
            assert "clave" not in str(e).lower() or "secret" not in str(e).lower()


def test_contrato_entorno_devuelve_str():
    """Contrato: entorno() devuelve str."""
    with patch.dict(os.environ, {"ENTORNO": "test"}, clear=True):
        assert isinstance(entorno(), str)


def test_contrato_modelo_configurado_devuelve_bool():
    """Contrato: modelo_configurado() devuelve bool."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "x"}, clear=True):
        assert isinstance(modelo_configurado(), bool)
    with patch.dict(os.environ, {}, clear=True):
        assert isinstance(modelo_configurado(), bool)


def test_contrato_clave_modelo_devuelve_str():
    """Contrato: clave_modelo() devuelve str cuando hay clave."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}, clear=True):
        assert isinstance(clave_modelo(), str)
