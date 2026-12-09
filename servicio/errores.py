"""
servicio.errores - Manejadores centralizados de errores de la API.

Convierte las excepciones en una estructura unificada ``ErrorRespuesta``:

- ``RequestValidationError`` → 422 ``entrada_invalida`` (sin eco del ``input``).
- ``StarletteHTTPException`` → código según ``CODIGOS`` (404/405, etc.).
- ``ModeloNoDisponible`` → 503 ``modelo_no_disponible`` (modelo real no disponible).
- ``Exception`` → 500 ``error_interno`` (log sin el mensaje de la excepción).
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.contratos import ContratoIncumplido
from servicio.respaldo import ModeloNoDisponible

logger = logging.getLogger("servicio")

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}

# Partes de ``loc`` que son ubicación, no nombre de campo.
_UBICACIONES = {"body", "query", "path", "header", "cookie"}


def error(estado: int, codigo: str, mensaje: str, **extra: Any) -> JSONResponse:
    """Construye una ``JSONResponse`` con la estructura unificada de error."""
    contenido: dict[str, Any] = {"codigo": codigo, "mensaje": mensaje}
    contenido.update(extra)
    return JSONResponse(status_code=estado, content=contenido)


# Partes de ``loc`` que son ubicación, no nombre de campo.
_UBICACIONES = {"body", "query", "path", "header", "cookie"}


def _nombre_campo(loc: tuple) -> str:
    """Devuelve el nombre del campo descartando índices numéricos y ubicación."""
    partes: list[str] = []
    for p in loc:
        if isinstance(p, int):
            continue
        s = str(p)
        if s.isdigit():
            continue
        if s in _UBICACIONES:
            continue
        partes.append(s)
    return ".".join(partes) or "cuerpo"


def entrada_invalida(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Maneja errores de validación de entrada (422) sin incluir el valor ``input``."""
    campos = [
        {
            "campo": _nombre_campo(err.get("loc", ())),
            "problema": err.get("msg", "valor inválido"),
        }
        for err in exc.errors()
    ]
    return error(422, "entrada_invalida", "La entrada no es válida.", campos=campos)


def error_http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Maneja errores HTTP de Starlette (404, 405, ...)."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


def error_interno(request: Request, exc: Exception) -> JSONResponse:
    """Maneja excepciones inesperadas (500) sin filtrar el mensaje original."""
    if isinstance(exc, ContratoIncumplido):
        # Log solo el detalle del contrato incumplido (sin valor recibido)
        logger.error(
            "contrato incumplido method=%s path=%s detalle=%s",
            request.method,
            request.url.path,
            str(exc),
        )
        return error(500, "error_interno", "Ocurrio un error inesperado.")

    logger.error(
        "error interno method=%s path=%s type=%s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def modelo_no_disponible(request: Request, exc: ModeloNoDisponible) -> JSONResponse:
    """Maneja ModeloNoDisponible (503) cuando el modelo real no está disponible y no hay respaldo."""
    logger.warning(
        "modelo no disponible method=%s path=%s motivo=%s",
        request.method,
        request.url.path,
        str(exc),
    )
    return error(503, "modelo_no_disponible", f"El modelo no esta disponible: {exc}.")


def registrar(app) -> None:
    """Registra los manejadores de error en la aplicación FastAPI."""
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(Exception, error_interno)


# Importar aquí para evitar imports circulares
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from typing import Any

logger = logging.getLogger("servicio")

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}

# Partes de ``loc`` que son ubicación, no nombre de campo.
_UBICACIONES = {"body", "query", "path", "header", "cookie"}


def error(estado: int, codigo: str, mensaje: str, **extra: Any) -> JSONResponse:
    """Construye una ``JSONResponse`` con la estructura unificada de error."""
    contenido: dict[str, Any] = {"codigo": codigo, "mensaje": mensaje}
    contenido.update(extra)
    return JSONResponse(status_code=estado, content=contenido)


# Partes de ``loc`` que son ubicación, no nombre de campo.
_UBICACIONES = {"body", "query", "path", "header", "cookie"}


def _nombre_campo(loc: tuple) -> str:
    """Devuelve el nombre del campo descartando índices numéricos y ubicación."""
    partes: list[str] = []
    for p in loc:
        if isinstance(p, int):
            continue
        s = str(p)
        if s.isdigit():
            continue
        if s in _UBICACIONES:
            continue
        partes.append(s)
    return ".".join(partes) or "cuerpo"


def entrada_invalida(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Maneja errores de validación de entrada (422) sin incluir el valor ``input``."""
    campos = [
        {
            "campo": _nombre_campo(err.get("loc", ())),
            "problema": err.get("msg", "valor inválido"),
        }
        for err in exc.errors()
    ]
    return error(422, "entrada_invalida", "La entrada no es válida.", campos=campos)


def error_http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Maneja errores HTTP de Starlette (404, 405, ...)."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


def error_interno(request: Request, exc: Exception) -> JSONResponse:
    """Maneja excepciones inesperadas (500) sin filtrar el mensaje original."""
    if isinstance(exc, ContratoIncumplido):
        # Log solo el detalle del contrato incumplido (sin valor recibido)
        logger.error(
            "contrato incumplido method=%s path=%s detalle=%s",
            request.method,
            request.url.path,
            str(exc),
        )
        return error(500, "error_interno", "Ocurrio un error inesperado.")

    logger.error(
        "error interno method=%s path=%s type=%s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app) -> None:
    """Registra los manejadores de error en la aplicación FastAPI."""
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(Exception, error_interno)
