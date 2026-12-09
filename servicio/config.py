"""
servicio.config - Configuración de entorno del servicio.

Los secretos se leen desde variables de entorno en el momento de la llamada
(no al importar el módulo), de modo que la clave nunca se incrusta en la imagen.
"""

from __future__ import annotations

import os


class ConfiguracionIncompleta(Exception):
    """Se lanza cuando falta una variable de entorno obligatoria."""


def entorno() -> str:
    """Devuelve el entorno actual (por defecto ``desarrollo``)."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado() -> bool:
    """Devuelve True si hay una clave de modelo configurada."""
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def clave_modelo() -> str:
    """Devuelve la clave del modelo; lanza si falta o está vacía."""
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave


def modelo_pedido() -> str:
    """Devuelve el modelo solicitado: "simulado" o "real"."""
    return os.environ.get("MODELO", "simulado")


def respaldo_permitido() -> bool:
    """Devuelve True si se permite usar respaldo simulado cuando el modelo real no está disponible."""
    return os.environ.get("PERMITIR_RESPALDO", "0") == "1"
