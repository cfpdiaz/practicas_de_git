"""
crear_ficha.py - Crea la ficha de diseño funcional (Paso 1 del Bloque 33).

Genera ``docs/ficha_diseno_funcional.md`` con las 5 secciones del Bloque 33 y
marcadores ``[COMPLETAR: ...]`` / ``[PENDIENTE: se completa en el Bloque 34]``.

Se NIEGA a sobrescribir el archivo si ya existe (para no destruir trabajo manual).
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DESTINO = RAIZ / "docs" / "ficha_diseno_funcional.md"

PLANTILLA = """# Ficha de Diseño Funcional — Asistente de Beneficios Internos

## 1. Problema de negocio
[COMPLETAR: quién, qué pasa hoy, cuánto cuesta (estimación) y resultado esperado, sin nombrar la solución]

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
[COMPLETAR: - RF-01: ... (al menos 3)]

### Requerimientos no funcionales
[COMPLETAR: - RNF-01: ... con número medible y criterio/prueba (al menos 2)]

### Alcance
[COMPLETAR: Imprescindible: / Deseable: / Fuera de alcance: (máximo 5 imprescindibles, cada RF en un solo cajón)]

## 3. Arquitectura de la solución
[COMPLETAR: Diagrama: docs/diagrama_arquitectura.png + 5 decisiones (Modelo, Chroma, Orquestacion, FastAPI, Docker)]

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
"""


def main() -> None:
    if DESTINO.exists():
        print(f"El archivo ya existe y NO se sobrescribe: {DESTINO}")
        sys.exit(0)

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(PLANTILLA, encoding="utf-8")
    print(f"Ficha creada en: {DESTINO}")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    main()
