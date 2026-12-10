"""
servicio.fundamentacion - Detección de problemas de respaldo en respuestas.

Compara una respuesta del modelo contra los fragmentos recuperados para
detectar cifras inventadas, fuentes inventadas y respuestas sin respaldo.
No importa ``servicio.cadena`` para poder probarse de forma aislada.
"""

from __future__ import annotations

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)


def problemas_de_respaldo(
    respuesta: str,
    fragmentos: list[dict[str, str]],
    sin_informacion: str,
) -> list[tuple[str, str]]:
    """Devuelve los problemas de respaldo de ``respuesta`` frente a ``fragmentos``.

    Cada problema es una tupla ``(codigo, detalle)``.
    """
    problemas: list[tuple[str, str]] = []

    # 1. Responder sin ningún fragmento recuperado.
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))

    # 2. Cifras inventadas: dígitos de la respuesta que no están en el apoyo.
    digitos_respuesta = list(
        dict.fromkeys(CIFRAS.findall(DOCUMENTOS.sub("", respuesta)))
    )
    digitos_apoyo = list(
        dict.fromkeys(CIFRAS.findall(" ".join(f["texto"] for f in fragmentos)))
    )
    for cifra in digitos_respuesta:
        if cifra not in digitos_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))

    # 3. Fuentes inventadas: documentos citados que no fueron recuperados.
    documentos_respuesta = list(dict.fromkeys(DOCUMENTOS.findall(respuesta)))
    fuentes = set()
    for f in fragmentos:
        fuentes.add(f["fuente"])
        fuentes.add(f["fuente"].rsplit("/", 1)[-1])
    for nombre in documentos_respuesta:
        if nombre not in fuentes:
            problemas.append(("fuente_inventada", f"{nombre} no se recupero"))

    return problemas
