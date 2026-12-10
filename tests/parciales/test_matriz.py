"""
tests.parciales.test_matriz - Pruebas unitarias del ejecutor de matrices.

Verifica ``motivos_de_falla`` y ``huella`` usando ``SimpleNamespace``
como doble de la respuesta HTTP.
"""

from __future__ import annotations

from types import SimpleNamespace

from ejecutar_matriz import huella, motivos_de_falla


def test_cumple_cuando_estado_y_contenido_coinciden():
    esperado = {"estado": 200, "contiene": ["seguro"]}
    respuesta = SimpleNamespace(
        status_code=200, text="respuesta con seguro", json=lambda: {}
    )
    assert motivos_de_falla(esperado, respuesta) == []


def test_avisa_del_estado_distinto():
    esperado = {"estado": 200}
    respuesta = SimpleNamespace(status_code=422, text="", json=lambda: {})
    motivos = motivos_de_falla(esperado, respuesta)
    assert motivos
    assert any("estado 422" in m for m in motivos)


def test_avisa_de_lo_que_falta_y_de_lo_que_sobra():
    esperado = {
        "estado": 200,
        "contiene": ["seguro"],
        "no_contiene": ["teletrabajo"],
    }
    respuesta = SimpleNamespace(
        status_code=200, text="respuesta de teletrabajo", json=lambda: {}
    )
    motivos = motivos_de_falla(esperado, respuesta)
    assert any("falta 'seguro'" in m for m in motivos)
    assert any("no debia aparecer 'teletrabajo'" in m for m in motivos)


def test_compara_las_fuentes_cuando_se_piden():
    esperado = {"estado": 200, "fuentes": ["manual.pdf"]}
    respuesta = SimpleNamespace(
        status_code=200, text="", json=lambda: {"fuentes": []}
    )
    motivos = motivos_de_falla(esperado, respuesta)
    assert any("fuentes" in m for m in motivos)


def test_contrato_los_motivos_son_una_lista_de_textos():
    esperado = {"estado": 200, "contiene": ["falta esto"]}
    respuesta = SimpleNamespace(
        status_code=200, text="otra cosa", json=lambda: {}
    )
    motivos = motivos_de_falla(esperado, respuesta)
    assert isinstance(motivos, list)
    assert all(isinstance(m, str) for m in motivos)


def test_la_huella_cambia_si_cambia_un_escenario():
    a = [
        {
            "id": "MP-01",
            "tipo": "valido",
            "escenario": "uno",
            "peticion": {},
            "esperado": {"estado": 200},
            "cubre": ["RF-01"],
        }
    ]
    b = [
        {
            "id": "MP-01",
            "tipo": "valido",
            "escenario": "dos",
            "peticion": {},
            "esperado": {"estado": 200},
            "cubre": ["RF-01"],
        }
    ]
    assert huella(a) != huella(b)
