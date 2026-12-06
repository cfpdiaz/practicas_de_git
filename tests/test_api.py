"""
tests.test_api - Suite de pruebas del servicio desde dentro (Bloque 36).

Parametriza la tabla ``CASOS`` y ejecuta cada caso contra ``TestClient`` con
``raise_server_exceptions=False``.
"""

from __future__ import annotations

import os

os.environ.setdefault("GEMINI_API_KEY", "")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from casos import CASOS, ejecutar_caso  # noqa: E402
from servicio.main import app  # noqa: E402

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso: dict) -> None:
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"esperado {caso['id']} con {caso['estado']} y '{caso['contiene']}', "
        f"obtenido {estado}: {cuerpo[:80]}"
    )
