"""
servicio.cadena - Cadena de procesamiento del Asistente de Beneficios Internos.

Separa la cadena real del asistente en cuatro componentes reutilizables
más una función orquestadora ``ejecutar``.
"""

from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any

from servicio.logica import (
    BENEFICIOS,
    SIN_CONTEXTO,
)

from servicio import seguridad

from servicio import fundamentacion

from servicio.contratos import (
    ContratoIncumplido,
    Fragmento,
    exigir,
)

logger = logging.getLogger("servicio")

# Instrucción del prompt: controla si se usa todo el contexto o solo una parte
INSTRUCCION = "Responde usando todo el contexto. Si no alcanza, dilo."


def sin_tildes(texto: str) -> str:
    """Quita las tildes, escritas como letra o como signo suelto."""
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


# ---------------------------------------------------------------------------
# 1. Recuperar fragmentos relevantes
# ---------------------------------------------------------------------------


def recuperar(pregunta: str) -> list[dict[str, str]]:
    """Devuelve una lista de fragmentos relevantes del dominio real.

    Cada fragmento tiene exactamente las claves ``"fuente"`` y ``"texto"``
    (ambas ``str``). Usa coincidencia por límites de palabra y maneja
    empates multi-tema. Devuelve ``[]`` si no hay coincidencias.
    """
    pregunta_norm = (pregunta or "").strip()
    if not pregunta_norm:
        return []

    consulta = sin_tildes(pregunta_norm.lower())
    mejores: list[dict] = []
    mejor_puntaje = 0

    for b in BENEFICIOS:
        puntaje = sum(
            1
            for clave in b["claves"]
            if re.search(rf"\b{re.escape(sin_tildes(clave.lower()))}\b", consulta)
        )
        if puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            mejores = [b]
        elif puntaje > 0 and puntaje == mejor_puntaje:
            mejores.append(b)

    if not mejores or mejor_puntaje == 0:
        return []

    fragmentos = []
    for b in mejores:
        fragmentos.append(
            {
                "fuente": b["fuente"],
                "texto": b["texto"],
            }
        )
    return fragmentos


# ---------------------------------------------------------------------------
# 2. Construir prompt
# ---------------------------------------------------------------------------


def construir_prompt(pregunta: str, fragmentos: list[dict[str, str]]) -> str:
    """Construye el texto del prompt incluyendo contexto y pregunta."""
    if not fragmentos:
        contexto = ""
    else:
        lineas = [f"- {f['texto']}" for f in fragmentos]
        contexto = "Contexto:\n" + "\n".join(lineas) + "\n\n"
    return f"{INSTRUCCION}\n{contexto}Pregunta: {pregunta}"


# ---------------------------------------------------------------------------
# 3. Modelo Simulado
# ---------------------------------------------------------------------------


class ModeloSimulado:
    """Modelo simulado que genera respuestas basadas en el contexto del prompt."""

    nombre = "simulado"

    def generar(self, prompt: str) -> str:
        """Genera una respuesta basada en el contexto del prompt."""
        # Extraer líneas de contexto
        lineas_contexto: list[str] = []
        en_contexto = False
        for linea in prompt.split("\n"):
            if linea.startswith("Contexto:"):
                en_contexto = True
                continue
            if en_contexto:
                if linea.startswith("Pregunta:"):
                    break
                if linea.startswith("- "):
                    lineas_contexto.append(linea[2:].strip())

        if not lineas_contexto:
            return "No tengo informacion suficiente y verificada para responder esto."

        # Si la instrucción pide "todo el contexto", devolver todas las líneas;
        # de lo contrario, devolver solo la primera línea.
        if "todo el contexto" in prompt.lower():
            return " ".join(lineas_contexto)
        else:
            return lineas_contexto[0] if lineas_contexto else "No tengo informacion suficiente y verificada para responder esto."


# ---------------------------------------------------------------------------
# 4. Empaquetar respuesta
# ---------------------------------------------------------------------------


def empaquetar(texto: str, fragmentos: list[dict[str, str]]) -> tuple[str, list[str]]:
    """Devuelve ``(texto, fuentes)`` con fuentes únicas preservando el orden."""
    fuentes = []
    vistos = set()
    for f in fragmentos:
        fuente = f["fuente"]
        if fuente not in vistos:
            vistos.add(fuente)
            fuentes.append(fuente)
    return texto, fuentes


# ---------------------------------------------------------------------------
# 5. Orquestador
# ---------------------------------------------------------------------------


class ModeloSimuladoReal:
    """Wrapper para mantener compatibilidad con la interfaz esperada."""

    def generar(self, prompt: str) -> str:
        modelo = ModeloSimulado()
        return modelo.generar(prompt)


def sin_fragmentos_sospechosos(
    fragmentos: list[dict[str, str]],
) -> list[dict[str, str]]:
    """Descarta fragmentos cuyo texto dispare la detección de inyección."""
    limpios: list[dict[str, str]] = []
    for f in fragmentos:
        regla = seguridad.detectar_inyeccion(f["texto"])
        if regla:
            logger.warning("fragmento descartado regla=%s", regla)
        else:
            limpios.append(f)
    return limpios


def ejecutar(
    pregunta: str, modelo: Any | None = None
) -> tuple[str, list[str]]:
    """Orquesta recuperar -> construir_prompt -> modelo.generar -> empaquetar."""
    if modelo is None:
        modelo = ModeloSimuladoReal()

    # 1. Detección de inyección en la pregunta
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.warning("pregunta rechazada regla=%s longitud=%d", regla, len(pregunta))
        return seguridad.RECHAZO, []

    # 2. Recuperar, validar contrato y descartar fragmentos sospechosos
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    fragmentos = sin_fragmentos_sospechosos(fragmentos)

    if not fragmentos:
        return SIN_CONTEXTO, []

    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)

    # Guardia: validar que modelo.generar devuelve str
    exigir(str, texto, "generar")

    # 3. Limpiar la salida de secretos e instrucciones internas
    texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION])

    # 4. Bloquear respuestas sin respaldo
    problemas = fundamentacion.problemas_de_respaldo(texto, fragmentos, SIN_CONTEXTO)
    if problemas:
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_CONTEXTO, []

    # Agregar citas de fuentes al texto
    fuentes_str = " ".join(f"[fuente: {f['fuente']}]" for f in fragmentos)
    texto = f"{texto} {fuentes_str}"

    return empaquetar(texto, fragmentos)


# Exportar símbolos públicos
__all__ = [
    "recuperar",
    "construir_prompt",
    "ModeloSimulado",
    "empaquetar",
    "ejecutar",
]
