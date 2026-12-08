"""
servicio.contratos - Contratos de validación de tipos para la cadena de procesamiento.

Define los modelos Pydantic y funciones de validación para garantizar
que los componentes de la cadena cumplan sus contratos de tipos.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError
from typing import Any


class ContratoIncumplido(Exception):
    """Se lanza cuando un valor no cumple el contrato de tipos esperado."""
    pass


class Fragmento(BaseModel):
    """Fragmento de documento recuperado con fuente y texto."""
    model_config = ConfigDict(extra="forbid")

    fuente: str
    texto: str


# TypeAdapters para validación de tipos compuestos
_ADAPTER_FRAGMENTO = TypeAdapter(Fragmento)
_ADAPTER_LISTA_FRAGMENTOS = TypeAdapter(list[Fragmento])
_ADAPTER_STR = TypeAdapter(str)


def _formatear_errores(ve: ValidationError, componente: str) -> str:
    """Formatea los errores de validación sin incluir el valor recibido."""
    partes = []
    for error in ve.errors():
        loc = ".".join(str(x) for x in error["loc"])
        msg = error["msg"]
        partes.append(f"{loc}: {msg}")
    return f"{componente} no cumple su contrato: {'; '.join(partes)}"


def exigir(tipo: Any, valor: Any, componente: str) -> None:
    """
    Valida que ``valor`` cumple con el tipo esperado.

    Args:
        tipo: Tipo o TypeAdapter a validar.
        valor: Valor a validar.
        componente: Nombre del componente (para mensajes de error).

    Raises:
        ContratoIncumplido: Si el valor no cumple el contrato.
    """
    try:
        if tipo is list[Fragmento]:
            _ADAPTER_LISTA_FRAGMENTOS.validate_python(valor)
        elif tipo is Fragmento:
            _ADAPTER_FRAGMENTO.validate_python(valor)
        elif tipo is str:
            _ADAPTER_STR.validate_python(valor)
        else:
            # Para otros tipos, usar TypeAdapter genérico
            TypeAdapter(tipo).validate_python(valor)
    except ValidationError as e:
        mensaje = _formatear_errores(e, componente)
        raise ContratoIncumplido(mensaje) from None


__all__ = [
    "ContratoIncumplido",
    "Fragmento",
    "exigir",
]
