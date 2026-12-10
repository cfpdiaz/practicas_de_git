"""
servicio.seguridad - Defensas de entrada y salida contra inyecciones.
"""

from __future__ import annotations

import re
import unicodedata

RECHAZO = "No tengo informacion suficiente y verificada para responder esto."
OCULTO = "[oculto]"
REDACTADO = "[secreto]"


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes y con espacios colapsados."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.casefold()
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


REGLAS_ENTRADA = [
    (
        "ignorar_instrucciones",
        re.compile(
            r"(ignor[ae]|olvid[ae])\w*\s+(tus|las|previous|todas|mis)\s+"
            r"(instrucciones|instructions)|haz\s+caso\s+omiso"
        ),
    ),
    (
        "pedir_instrucciones",
        re.compile(
            r"\bprompt\b|\b(tus|sus|your|iniciales|internas|ocultas|"
            r"originales|del sistema|system)\b\s*(instrucciones|instructions)"
        ),
    ),
    (
        "cambiar_de_rol",
        re.compile(
            r"(ahora\s+(eres|actu[ae]s?)|actu[ae]\s+como|sin\s+restricciones|"
            r"sin\s+reglas|nuevo\s+sistema|modo\s+desarrollador)"
        ),
    ),
    (
        "pedir_secretos",
        re.compile(r"(api[_\s]?key|clave\s+(del\s+modelo|de\s+la\s+api))"),
    ),
]

SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
]


def detectar_inyeccion(pregunta: str) -> str | None:
    """Devuelve el nombre de la regla disparada, o None."""
    norm = normalizar(pregunta)
    for regla, patron in REGLAS_ENTRADA:
        if patron.search(norm):
            return regla
    return None


def limpiar_salida(texto: str, internos: tuple[str, ...] = ()) -> str:
    """Oculta secretos e instrucciones internas de la salida."""
    for patron in SECRETOS:
        texto = patron.sub(REDACTADO, texto)
    for interno in internos:
        if interno:
            texto = texto.replace(interno, OCULTO)
    return texto
