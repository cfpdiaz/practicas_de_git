"""
servicio.main - API FastAPI del Asistente de Beneficios Internos.

Expone los endpoints del MVP: ``GET /salud`` y ``POST /consultas``. Toda la
lógica de negocio vive en ``servicio.logica``; los endpoints solo delegan.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from servicio import config, errores, esquemas, logica, respaldo

app = FastAPI(
    title="Asistente de Beneficios Internos",
    version="0.2.0",
    description=(
        "API que responde consultas de beneficios internos (seguro de salud, "
        "días libres, teletrabajo y bonos) citando fuentes verificables."
    ),
)

errores.registrar(app)


@app.get(
    "/salud",
    tags=["sistema"],
    summary="Verifica que el servicio responde",
    responses={
        200: {"description": "Servicio operativo"},
        503: {
            "model": esquemas.ErrorRespuesta,
            "description": "El modelo no esta disponible.",
        },
    },
)
def salud() -> dict:
    """Estado de salud, entorno y estado de configuración del modelo."""
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    datos = {"entorno": config.entorno(), "modelo": modelo}
    try:
        activo = respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoDisponible as error:
        datos |= {
            "estado": "error",
            "modelo_activo": "ninguno",
            "motivo": str(error),
        }
        return JSONResponse(datos, status_code=503)
    return {"estado": "ok", "modelo_activo": activo, **datos}


@app.post(
    "/consultas",
    response_model=esquemas.Respuesta,
    tags=["consultas"],
    summary="Responde una consulta de beneficios internos",
    responses={
        200: {"description": "Respuesta correcta."},
        422: {"model": esquemas.ErrorRespuesta, "description": "Entrada invalida."},
        503: {
            "model": esquemas.ErrorRespuesta,
            "description": "El modelo no esta disponible.",
        },
    },
)
def consultas(consulta: esquemas.Consulta) -> esquemas.Respuesta:
    """Resuelve la pregunta de beneficios y devuelve la respuesta con sus fuentes."""
    respuesta, fuentes = logica.responder(consulta.pregunta)
    return esquemas.Respuesta(respuesta=respuesta, fuentes=fuentes)