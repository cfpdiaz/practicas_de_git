"""
verificar_entorno.py - Verificación de entorno del Gate 2.

Comprueba que el entorno virtual cumple los requisitos del servicio RAG:

- Python >= 3.10.
- Paquetes ``langchain-core``, ``langchain-chroma``, ``langgraph``,
  ``python-dotenv`` y ``pytest``.
- La variable de API definida en ``.env`` existe (sin imprimir su valor).
- El índice persistente ``indice_gate2/`` existe y no está vacío.

Sale con código ``0`` si todo está listo, o ``1`` si falta algo.
"""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path


PAQUETES = {
    "langchain_core": "langchain-core",
    "langchain_chroma": "langchain-chroma",
    "langgraph": "langgraph",
    "dotenv": "python-dotenv",
    "pytest": "pytest",
}

# Este repositorio usa ``API_KEY`` (ver .env.example), no GROQ_API_KEY/GEMINI_API_KEY.
VARIABLE_API = "API_KEY"


def _chequear_python() -> list[str]:
    errores = []
    version = sys.version_info
    if version < (3, 10):
        errores.append(
            f"Python 3.10+ requerido; se encontró {version.major}.{version.minor}"
        )
    return errores


def _chequear_paquetes() -> list[str]:
    errores = []
    for modulo, distribucion in PAQUETES.items():
        try:
            importlib.import_module(modulo)
        except ImportError:
            errores.append(f"Falta el paquete '{distribucion}' (módulo '{modulo}')")
    return errores


def _chequear_variable_api() -> list[str]:
    errores = []
    from dotenv import load_dotenv

    load_dotenv()
    valor = os.getenv(VARIABLE_API)
    # No se imprime el valor de la clave: solo se verifica su presencia.
    if not valor:
        errores.append(
            f"Falta la variable de entorno '{VARIABLE_API}' en .env "
            "(no se imprime su valor por seguridad)"
        )
    return errores


def _chequear_indice() -> list[str]:
    errores = []
    from servicio_rag import INDICE_DIR, cargar_indice

    # Cargar (o crear) el índice y verificar que quede poblado.
    _, estado = cargar_indice()
    indice = Path(INDICE_DIR)
    if not indice.exists() or not any(indice.iterdir()):
        errores.append(f"El índice '{INDICE_DIR}' no existe o está vacío")
    return errores


def main() -> None:
    errores: list[str] = []
    errores += _chequear_python()
    errores += _chequear_paquetes()
    errores += _chequear_variable_api()
    errores += _chequear_indice()

    print(f"Python: {sys.version.split()[0]}")
    if errores:
        print("El entorno NO está listo. Problemas detectados:")
        for error in errores:
            print(f"  - {error}")
        sys.exit(1)

    print("Entorno listo: Python, paquetes, API_KEY (.env) e índice verificados.")
    sys.exit(0)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    main()
