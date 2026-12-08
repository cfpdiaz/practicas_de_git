"""
diagnostico.py - Diagnóstico en vivo de la cadena de procesamiento.

Ejecuta paso a paso: recuperar -> construir_prompt -> generar -> empaquetar
para una pregunta del dominio de beneficios de RRHH.
"""

from __future__ import annotations

import sys
from typing import Any

from servicio.cadena import (
    recuperar,
    construir_prompt,
    ModeloSimuladoReal,
    empaquetar,
)


def forma(valor: Any) -> str:
    """Representación compacta del valor para diagnóstico."""
    if isinstance(valor, list):
        return f"list[{len(valor)}]"
    if isinstance(valor, dict):
        return f"dict{{{', '.join(valor.keys())}}}"
    return type(valor).__name__


def paso(nombre: str, funcion, *args) -> Any:
    """Ejecuta un paso del diagnóstico e imprime el resultado."""
    print(f"  Paso: {nombre}")
    resultado = funcion(*args)
    print(f"    ok -> {forma(resultado)}")
    return resultado


def main() -> int:
    """Ejecuta el diagnóstico completo para una pregunta."""
    if len(sys.argv) > 1:
        pregunta = sys.argv[1]
    else:
        # Pregunta por defecto del dominio de beneficios de RRHH
        pregunta = "¿Qué cubre el seguro de salud?"

    print(f"Diagnóstico para: '{pregunta}'")
    print()

    try:
        # Paso 1: recuperar
        pregunta_demo = "¿Qué cubre el seguro de salud?"
        fragmentos = paso("recuperar", recuperar, pregunta_demo)

        # Paso 2: construir_prompt
        prompt = paso("construir_prompt", construir_prompt, pregunta_demo, fragmentos)

        # Paso 3: generar
        modelo = ModeloSimuladoReal()
        texto = paso("generar", modelo.generar, prompt)

        # Paso 4: empaquetar
        fragmentos = recuperar(pregunta_demo)
        paso("empaquetar", empaquetar, texto, fragmentos)

        print()
        print("[OK] Diagnóstico completado: 4 pasos ok")
        return 0

    except Exception as e:
        print(f"  [FALLA] {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())