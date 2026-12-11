"""
tests/parciales/test_api_md.py - Pruebas unitarias para generar_api_md.py
"""

from __future__ import annotations

import sys

import pytest
from fastapi.testclient import TestClient

import ejemplos_api
import generar_api_md as g
from servicio.main import app


@pytest.fixture
def cliente():
    return TestClient(app, raise_server_exceptions=False)


def test_curl_de_un_get():
    """GET sin cuerpo genera curl simple."""
    ej = {"metodo": "GET", "ruta": "/salud", "json": None}
    cmd = g.curl(ej)
    assert cmd == "curl -s http://127.0.0.1:8000/salud"
    assert "-X" not in cmd
    assert "-H" not in cmd
    assert "-d" not in cmd


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    """POST con JSON incluye Content-Type y -d con ensure_ascii=False."""
    ej = {
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Qué cubre?"},
    }
    cmd = g.curl(ej)
    assert "Content-Type: application/json" in cmd
    assert "-d '{\"pregunta\": \"¿Qué cubre?\"}'" in cmd
    assert "-X POST" in cmd


def test_regla_resume_longitud_y_formato():
    """regla() resume minLength/maxLength y pattern."""
    assert g.regla({"minLength": 3, "maxLength": 500}) == "3 a 500 caracteres"
    assert (
        g.regla({"minLength": 1, "maxLength": 10, "pattern": "^[A-Z]+$"})
        == "1 a 10 caracteres, formato `^[A-Z]+$`"
    )
    assert g.regla({"pattern": "\\d+"}) == "formato `\\d+`"
    assert g.regla({"type": "string"}) == "sin restriccion"
    assert g.regla({}) == "sin restriccion"


def test_los_envios_se_documentan_bajo_su_plantilla():
    """ruta_de mapea rutas a plantilla OpenAPI (/envios/{pedido_id})."""
    assert g.ruta_de("/envios/123") == "/envios/{pedido_id}"
    assert g.ruta_de("/envios/abc") == "/envios/{pedido_id}"
    assert g.ruta_de("/salud") == "/salud"
    assert g.ruta_de("/consultas") == "/consultas"
    assert g.ruta_de("/envios/") == "/envios/"


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    """--comprobar falla (exit 1) si docs/api.md esta desactualizado."""
    salida = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", salida)

    # Escribir contenido viejo
    salida.write_text("# Viejo\n", encoding="utf-8")

    # Ejecutar main con --comprobar
    # Necesitamos que app.openapi() devuelva algo valido
    # El main usa from servicio.main import app, asi que monkeypatch en g.app
    original_openapi = g.app.openapi
    g.app.openapi = lambda: {
        "paths": {
            "/salud": {
                "get": {
                    "summary": "Salud",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/consultas": {
                "post": {
                    "summary": "Consultas",
                    "responses": {
                        "200": {"description": "OK"},
                        "422": {"description": "Error"},
                    },
                }
            },
        },
        "components": {"schemas": {}},
    }

    # Usar EJEMPLOS minimos para que sin_ejemplos pase
    original_ejemplos = g.EJEMPLOS[:]
    g.EJEMPLOS = [
        {"id": "E-01", "titulo": "Salud", "metodo": "GET", "ruta": "/salud"},
        {
            "id": "E-02",
            "titulo": "Consulta",
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "test"},
        },
    ]
    # Tambien parchear en el modulo original para consistencia (sin_ejemplos usa ejemplos_api.EJEMPLOS)
    monkeypatch.setattr(ejemplos_api, "EJEMPLOS", g.EJEMPLOS)

    try:
        codigo = g.main(["--comprobar"])
        assert codigo == 1, f"esperado 1, obtuve {codigo}"
    finally:
        g.app.openapi = original_openapi
        g.EJEMPLOS = original_ejemplos


def test_comprobar_acepta_el_documento_nuevo(tmp_path, monkeypatch):
    """--comprobar pasa (exit 0) si docs/api.md coincide exactamente."""
    salida = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", salida)

    # Generar documento actual primero
    original_openapi = g.app.openapi
    g.app.openapi = lambda: {
        "paths": {
            "/salud": {
                "get": {
                    "summary": "Salud",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/consultas": {
                "post": {
                    "summary": "Consultas",
                    "responses": {
                        "200": {"description": "OK"},
                        "422": {"description": "Error"},
                    },
                }
            },
        },
        "components": {"schemas": {}},
    }

    original_ejemplos = g.EJEMPLOS[:]
    g.EJEMPLOS = [
        {"id": "E-01", "titulo": "Salud", "metodo": "GET", "ruta": "/salud"},
        {
            "id": "E-02",
            "titulo": "Consulta",
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "test"},
        },
    ]
    # Tambien parchear en el modulo original para consistencia (sin_ejemplos usa ejemplos_api.EJEMPLOS)
    monkeypatch.setattr(ejemplos_api, "EJEMPLOS", g.EJEMPLOS)

    try:
        # Generar el documento correcto
        g.main([])  # sin --comprobar escribe
        # Ahora comprobar
        codigo = g.main(["--comprobar"])
        assert codigo == 0, f"esperado 0, obtuve {codigo}"
    finally:
        g.app.openapi = original_openapi
        g.EJEMPLOS = original_ejemplos


def test_todas_las_operaciones_tienen_ejemplos():
    """Con EJEMPLOS actual, sin_ejemplos devuelve lista vacia."""
    spec = app.openapi()
    faltan = g.sin_ejemplos(spec)
    assert faltan == [], f"operaciones sin ejemplo: {faltan}"


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    """Si quitamos E-01 y E-08, sin_ejemplos nombra 'GET /salud'."""
    original_ejemplos = g.EJEMPLOS[:]
    # Quitar E-01 y E-08 (GET /salud)
    g.EJEMPLOS = [e for e in g.EJEMPLOS if e["id"] not in ("E-01", "E-08")]
    # Tambien parchear en el modulo original para consistencia
    monkeypatch.setattr(ejemplos_api, "EJEMPLOS", g.EJEMPLOS)
    spec = app.openapi()
    faltan = g.sin_ejemplos(spec)
    assert "GET /salud" in faltan, f"esperado 'GET /salud' en {faltan}"
    # Restaurar no necesario, monkeypatch lo hace automaticamente


# Ejecutar solo este archivo si se llama directamente
if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))