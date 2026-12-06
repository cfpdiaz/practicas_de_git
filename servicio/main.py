"""
servicio.main - API FastAPI del Asistente de Beneficios Internos.

Expone los endpoints del MVP: ``GET /salud`` y ``POST /consultas``. Toda la
lógica de negocio vive en ``servicio.logica``; los endpoints solo delegan.
"""

from __future__ import annotations

from fastapi import FastAPI

from servicio import config, errores, esquemas, logica

app = FastAPI(
    title="Asistente de Beneficios Internos",
    version="0.2.0",
    description=(
        "API que responde consultas de beneficios internos (seguro de salud, "
        "días libres, teletrabajo y bonos) citando fuentes verificables."
    ),
)

errores.registrar(app)


@app.get("/salud", tags=["sistema"], summary="Verifica que el servicio responde")
def salud() -> dict:
    """Estado de salud, entorno y estado de configuración del modelo."""
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": "configurado" if config.modelo_configurado() else "sin clave",
    }


@app.post(
    "/consultas",
    response_model=esquemas.Respuesta,
    tags=["consultas"],
    summary="Responde una consulta de beneficios internos",
    responses={422: {"model": esquemas.ErrorRespuesta, "description": "Entrada invalida."}},
)
def consultas(consulta: esquemas.Consulta) -> esquemas.Respuesta:
    """Resuelve la pregunta de beneficios y devuelve la respuesta con sus fuentes."""
    respuesta, fuentes = logica.responder(consulta.pregunta)
    return esquemas.Respuesta(respuesta=respuesta, fuentes=fuentes)
