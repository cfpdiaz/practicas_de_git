"""
verificar_fastapi.py - Verificación de dependencias del Bloque 35.

Imprime las versiones instaladas de FastAPI, Uvicorn, Pydantic y httpx, e
importa ``FastAPI``, ``BaseModel`` y ``TestClient`` para confirmar que el stack
de la API funciona. Sale con código 0 si todo está disponible.
"""

from __future__ import annotations

import importlib.metadata
import sys

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.testclient import TestClient


class Ping(BaseModel):
    mensaje: str


app = FastAPI(title="verificacion")


@app.get("/ping")
def ping() -> Ping:
    return Ping(mensaje="pong")


def main() -> int:
    paquetes = ("fastapi", "uvicorn", "pydantic", "httpx")

    print("Versiones instaladas:")
    for paquete in paquetes:
        version = importlib.metadata.version(paquete)
        print(f"  {paquete}=={version}")

    cliente = TestClient(app)
    respuesta = cliente.get("/ping")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"mensaje": "pong"}

    print("FastAPI + BaseModel + TestClient: OK (respuesta /ping -> 200)")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
