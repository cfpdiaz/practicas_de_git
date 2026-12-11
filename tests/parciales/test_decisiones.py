"""
tests/parciales/test_decisiones.py - Pruebas de verificar_decisiones.
"""

from __future__ import annotations

import sys

import pytest

import verificar_decisiones as vd


def test_las_decisiones_se_leen_con_sus_campos():
    """leer_decisiones devuelve decisiones con los 5 campos completos."""
    decisiones = vd.leer_decisiones()
    assert len(decisiones) >= vd.MINIMO_DECISIONES
    for d in decisiones:
        for campo in vd.CAMPOS:
            assert d.get(campo, "").strip(), f"{d['id']} sin {campo}"


def test_una_decision_sin_costo_no_pasa():
    """Una decisión sin Costo falla DEC-1 y DEC-2."""
    decisiones = [dict(d) for d in vd.leer_decisiones()]
    decisiones[0].pop("Costo", None)
    ok1, _ = vd.decisiones_completas(decisiones)
    ok2, _ = vd.costos_reales(decisiones)
    assert not ok1
    assert not ok2


def test_las_limitaciones_se_leen_de_la_tabla():
    """leer_limitaciones devuelve las 5 filas LIM-01..LIM-05."""
    filas = vd.leer_limitaciones()
    ids = {f["id"] for f in filas}
    assert {"LIM-01", "LIM-02", "LIM-03", "LIM-04", "LIM-05"} <= ids


def test_toda_limitacion_declarada_esta_registrada():
    """DEC-4 pasa con las filas actuales."""
    ok, evidencia = vd.limitaciones_completas(vd.leer_limitaciones())
    assert ok, evidencia


def test_una_limitacion_declarada_y_no_registrada_se_nombra():
    """Quitar LIM-03 hace fallar DEC-4 y nombra ataques:A-07."""
    filas = vd.leer_limitaciones()
    sin_lim03 = [f for f in filas if f["id"] != "LIM-03"]
    ok, evidencia = vd.limitaciones_completas(sin_lim03)
    assert not ok
    assert "ataques:A-07" in evidencia


def test_un_id_dentro_de_otra_palabra_no_cuenta_como_decision():
    """El patrón ID_D no cuenta D-NN dentro de otra palabra."""
    assert vd.ID_D.findall("D-01 y D-02") == ["D-01", "D-02"]
    assert vd.ID_D.findall("XD-01 D-012") == []


def test_el_riesgo_debe_listar_los_origenes_de_la_limitacion(monkeypatch):
    """Un origen corto no listado en el riesgo hace fallar DEC-5."""
    filas = vd.leer_limitaciones()
    copia = [dict(r) for r in vd.riesgos.RIESGOS]
    for r in copia:
        if r["id"] == "R-09":
            r["limites"] = [x for x in r["limites"] if x != "MP-08"]
    monkeypatch.setattr(vd.riesgos, "RIESGOS", copia)
    ok, _ = vd.limitaciones_utiles(filas)
    assert not ok


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
