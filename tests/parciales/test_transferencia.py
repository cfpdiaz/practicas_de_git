"""
tests/parciales/test_transferencia.py - Pruebas unitarias de transferencia.
"""

from __future__ import annotations

import sys

import pytest

import registrar_transferencia as r
import transferencia as t
import verificar_transferencia as v


def test_cumple_compara_minutos_y_preguntas():
    """cumple() es True solo dentro de la meta de minutos y preguntas."""
    assert r.cumple({"minutos": 30, "preguntas": 0}) is True
    assert r.cumple({"minutos": 19, "preguntas": 0}) is True
    assert r.cumple({"minutos": 31, "preguntas": 0}) is False
    assert r.cumple({"minutos": 30, "preguntas": 1}) is False


def test_preguntas_coinciden_con_las_pasadas():
    """Con los datos actuales, TRA-3 pasa."""
    ok, evidencia = v.preguntas_coherentes()
    assert ok, evidencia


def test_pregunta_de_mas_detecta(monkeypatch):
    """Una pregunta de mas en las observaciones hace fallar TRA-3."""
    extra = {
        "id": "T-07",
        "pasada": 1,
        "pregunto": True,
        "causa": "documentacion",
        "estado": "resuelta",
        "descripcion": "Otra pregunta al autor.",
        "arreglo": "Ninguno.",
        "verificacion": ("docs/api.md", "Beneficios cubiertos"),
    }
    monkeypatch.setattr(t, "OBSERVACIONES", t.OBSERVACIONES + [extra])
    ok, _ = v.preguntas_coherentes()
    assert not ok


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    """Una observacion de producto sin ref valido hace fallar TRA-5."""
    copia = []
    for obs in t.OBSERVACIONES:
        nuevo = dict(obs)
        if nuevo["id"] == "T-05":
            nuevo.pop("ref", None)
        copia.append(nuevo)
    monkeypatch.setattr(t, "OBSERVACIONES", copia)
    ok, _ = v.productos_declarados()
    assert not ok


def test_huella_cambia(monkeypatch):
    """La huella cambia cuando cambian las observaciones."""
    original = r.huella()
    copia = [dict(obs) for obs in t.OBSERVACIONES]
    copia[0]["descripcion"] = "Descripcion distinta."
    monkeypatch.setattr(t, "OBSERVACIONES", copia)
    assert r.huella() != original


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
