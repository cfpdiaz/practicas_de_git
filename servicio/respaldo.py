"""
servicio.respaldo - Selección y validación del modelo activo (real, simulado, respaldo).

Implementa la política de respaldo ante piezas incompletas siguiendo 5 reglas:
1. Modelo real tiene prioridad si está disponible (clave + cliente).
2. Si modelo real no disponible y respaldo permitido → usa respaldo.
3. Si modelo real no disponible y NO hay respaldo → falla con 503.
4. Modelo simulado es predeterminado si no se pide "real".
5. Transparencia: /salud siempre reporta qué modelo está activo.
"""

from __future__ import annotations


CLIENTE_INTEGRADO = False


class ModeloNoDisponible(Exception):
    """Se lanza cuando el modelo real no está disponible y no hay respaldo permitido."""
    pass


class ModeloReal:
    """Modelo real (Gemini u otro proveedor externo)."""

    nombre = "real"

    @staticmethod
    def motivo_no_disponible() -> str | None:
        """Devuelve la razón por la que el modelo real no está disponible, o None si está OK."""
        from servicio.config import modelo_configurado
        if not modelo_configurado():
            return "falta GEMINI_API_KEY"
        if not CLIENTE_INTEGRADO:
            return "el cliente de Gemini aun no esta integrado"
        return None

    def generar(self, prompt: str) -> str:
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoDisponible(motivo)
        raise ModeloNoDisponible("cliente real sin implementar")


class ModeloRespaldo:
    """Modelo de respaldo (simulado) que se usa cuando el modelo real no está disponible."""

    nombre = "respaldo"

    def generar(self, prompt: str) -> str:
        # Delegar a ModeloSimulado para la generación
        from servicio.cadena import ModeloSimulado
        modelo = ModeloSimulado()
        return modelo.generar(prompt)


def elegir_modelo():
    """
    Selecciona el modelo apropiado según la configuración y disponibilidad.

    Reglas de prioridad:
    1. Si modelo_pedido != "real" → ModeloSimulado (simulado por defecto).
    2. Si modelo_pedido == "real" y ModeloReal está disponible → ModeloReal.
    3. Si modelo_pedido == "real" pero ModeloReal no disponible:
       - Si respaldo_permitido() → ModeloRespaldo (simulado).
       - Sino → lanza ModeloNoDisponible con el motivo.
    """
    from servicio.config import modelo_pedido, respaldo_permitido

    pedido = modelo_pedido()

    # Si no se pide "real", usar simulado directamente
    if pedido != "real":
        from servicio.cadena import ModeloSimulado
        return ModeloSimulado()

    # Verificar si el modelo real está disponible
    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()

    # Modelo real no disponible: ¿se permite respaldo?
    if respaldo_permitido():
        return ModeloRespaldo()

    # No hay respaldo permitido → fallar
    raise ModeloNoDisponible(motivo)


class ModeloNoDisponible(Exception):
    """Se lanza cuando el modelo real no está disponible y no hay respaldo permitido."""
    pass


class ModeloRespaldo:
    """Modelo de respaldo (simulado) que se usa cuando el modelo real no está disponible."""

    nombre = "respaldo"

    def generar(self, prompt: str) -> str:
        # Delegar a ModeloSimulado para la generación
        from servicio.cadena import ModeloSimulado
        modelo = ModeloSimulado()
        return modelo.generar(prompt)


class ModeloReal:
    """Modelo real (Gemini u otro proveedor externo)."""

    nombre = "real"

    @staticmethod
    def motivo_no_disponible() -> str | None:
        """Devuelve la razón por la que el modelo real no está disponible, o None si está OK."""
        from servicio.config import modelo_configurado
        if not modelo_configurado():
            return "falta GEMINI_API_KEY"
        if not CLIENTE_INTEGRADO:
            return "el cliente de Gemini aun no esta integrado"
        return None

    def generar(self, prompt: str) -> str:
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoDisponible(motivo)
        raise ModeloNoDisponible("cliente real sin implementar")


class ModeloNoDisponible(Exception):
    """Se lanza cuando el modelo real no está disponible y no hay respaldo permitido."""
    pass