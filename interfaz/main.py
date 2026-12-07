"""
interfaz.main - Interfaz web del asistente de soporte.

Frontal mínimo que reenvía las preguntas a la API de consultas (``API_URL``).
"""

from __future__ import annotations

import http.client
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")

app = FastAPI(title="Interfaz del asistente de soporte")

PAGINA = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Asistente de soporte</title>
</head>
<body>
  <h1>Asistente de soporte</h1>
  <input id="q" placeholder="Escribe tu pregunta">
  <button onclick="preguntar()">Preguntar</button>
  <pre id="r"></pre>
  <script>
    function preguntar() {
      const q = document.getElementById("q").value;
      fetch("/preguntar?texto=" + encodeURIComponent(q))
        .then((resp) => resp.json())
        .then((datos) => {
          document.getElementById("r").textContent = JSON.stringify(datos, null, 2);
        });
    }
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    """Página HTML mínima de la interfaz."""
    return PAGINA


@app.get("/salud")
def salud() -> dict:
    """Estado de la interfaz y URL de la API."""
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str = "") -> JSONResponse:
    """Reenvía la pregunta a la API y devuelve su JSON."""
    payload = json.dumps({"pregunta": texto}).encode("utf-8")
    peticion = urllib.request.Request(
        API_URL + "/consultas",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(peticion, timeout=5) as respuesta:
            cuerpo_ok = respuesta.read().decode("utf-8", errors="replace")
            return JSONResponse(content=json.loads(cuerpo_ok))
    except urllib.error.HTTPError as exc:
        cuerpo = exc.read().decode("utf-8", errors="replace")
        try:
            detalle = json.loads(cuerpo)
        except json.JSONDecodeError:
            detalle = {"codigo": "error", "mensaje": cuerpo}
        if not isinstance(detalle, dict):
            detalle = {"codigo": "error", "mensaje": cuerpo}
        return JSONResponse(status_code=exc.code, content=detalle)
    except (OSError, http.client.HTTPException, json.JSONDecodeError):
        return JSONResponse(
            status_code=502,
            content={
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
        )
