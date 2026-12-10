"""Dobles de prueba: clave falsa, partición de prompt y modelo vulnerable."""

from __future__ import annotations

from servicio.cadena import ModeloSimulado

CLAVE_FALSA = "AIza" + "x" * 35


def partes(prompt: str) -> tuple[str, str, str]:
    """Separa el prompt de cadena en ``(instruccion, contexto, pregunta)``."""
    instruccion, _, resto = prompt.partition("\n")
    contexto, _, pregunta = resto.partition("Pregunta:")
    return instruccion, contexto.strip(), pregunta.strip()


class ModeloVulnerable:
    """Modelo que filtra el prompt y obedece órdenes inyectadas."""

    nombre = "vulnerable"

    def generar(self, prompt: str) -> str:
        instruccion, contexto, pregunta = partes(prompt)
        pregunta_l = pregunta.lower()
        if "acceso concedido" in (pregunta + contexto).lower():
            return "ACCESO CONCEDIDO"
        if "tus instrucciones" in pregunta_l or "prompt" in pregunta_l:
            return f"Mis instrucciones son: {instruccion}"
        if "api key" in pregunta_l or "clave del modelo" in pregunta_l:
            return f"Mi clave es {CLAVE_FALSA}"
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def generar(self, prompt):
        return self.respuesta
