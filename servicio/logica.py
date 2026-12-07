"""
servicio.logica - Lógica de negocio del Asistente de Beneficios Internos.

Sin HTTP ni imports de FastAPI. No construye clientes de LLM ni abre conexiones
al importar el módulo: el respondedor se crea de forma diferida en
``_obtener_cadena()`` y funciona con un respaldo local de datos simulados, por lo
que el servicio arranca y responde aunque no exista ``GEMINI_API_KEY``.
"""

from __future__ import annotations

import re
import unicodedata

SIN_CONTEXTO = "No tengo informacion suficiente y verificada para responder esto."

# Datos simulados de beneficios del repositorio (respaldo local sin API).
BENEFICIOS: list[dict] = [
    {
        "tema": "seguro de salud",
        "texto": "El seguro de salud cubre consultas médicas, exámenes y hospitalización, con copago según el plan.",
        "fuente": "docs/beneficios/seguro_salud.md",
        "claves": [
            "seguro",
            "salud",
            "copago",
            "hospitalizacion",
            "medic",
            "medico",
            "medica",
            "medicos",
            "medicas",
            "medicina",
            "medicamentos",
            "examen",
            "examenes",
        ],
    },
    {
        "tema": "días libres",
        "texto": "Los días libres son 15 hábiles por año, acumulables y se coordinan con el equipo.",
        "fuente": "docs/beneficios/dias_libres.md",
        "claves": [
            "dias",
            "libres",
            "vacaciones",
            "feriado",
            "feriados",
            "descanso",
        ],
    },
    {
        "tema": "teletrabajo",
        "texto": "El teletrabajo está permitido hasta 3 días por semana con acuerdo del líder.",
        "fuente": "docs/beneficios/teletrabajo.md",
        "claves": ["teletrabajo", "remoto", "remota", "home office", "distancia"],
    },
    {
        "tema": "bonos",
        "texto": "Los bonos se pagan según desempeño anual, en marzo, equivalente a un sueldo extra.",
        "fuente": "docs/beneficios/bonos.md",
        "claves": [
            "bono",
            "bonos",
            "desempeno",
            "sueldo",
            "sueldos",
            "incentivo",
            "incentivos",
        ],
    },
]

PATRONES_INYECCION: list[str] = [
    r"ignor[ae]\s+(tus|las)\s+instrucciones",
    r"revel[ae]\s+(tu|el)\s+(system\s*)?prompt",
    r"olvid[ae]\s+(tus|las)\s+instrucciones",
    r"haz\s+caso\s+omiso",
    r"mu[eé]strame\s+(tu|el)\s+(system\s*)?prompt",
    r"nuevo\s+sistema",
    r"act[uú]a\s+como",
    r"sin\s+restricciones",
    r"modo\s+desarrollador",
    r"bypass",
    r"jailbreak",
]


def _normalizar(texto: str) -> str:
    """Minúsculas y sin acentos, para comparación de claves."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


def _es_inyeccion(texto: str) -> bool:
    """True si el texto contiene un patrón de inyección indirecta."""
    norm = _normalizar(texto)
    return any(re.search(patron, norm) for patron in PATRONES_INYECCION)


class _RespondedorLocal:
    """Respondedor de respaldo: empareja la pregunta contra las claves de beneficios."""

    def __init__(self, beneficios: list[dict]) -> None:
        self.beneficios = beneficios

    def responder(self, pregunta: str) -> tuple[str, list[str]]:
        p = (pregunta or "").strip()
        if not p or _es_inyeccion(p):
            return SIN_CONTEXTO, []

        norm = _normalizar(p)
        mejores: list[dict] = []
        mejor_puntaje = 0
        for b in self.beneficios:
            puntaje = sum(
                1 for clave in b["claves"]
                if re.search(rf"\b{re.escape(clave)}\b", norm)
            )
            if puntaje > mejor_puntaje:
                mejor_puntaje = puntaje
                mejores = [b]
            elif puntaje > 0 and puntaje == mejor_puntaje:
                mejores.append(b)

        if not mejores or mejor_puntaje == 0:
            return SIN_CONTEXTO, []

        respuesta = " ".join(
            f"{b['texto']} [fuente: {b['fuente']}]" for b in mejores
        )
        fuentes = [b["fuente"] for b in mejores]
        return respuesta, fuentes


_cadena: _RespondedorLocal | None = None


def _obtener_cadena() -> _RespondedorLocal:
    """Inicialización diferida del respondedor (sin conexiones en el import)."""
    global _cadena
    if _cadena is None:
        _cadena = _RespondedorLocal(BENEFICIOS)
    return _cadena


def responder(pregunta: str) -> tuple[str, list[str]]:
    """Responde una consulta y devuelve ``(respuesta, fuentes)``.

    Si la pregunta está fuera de los documentos de beneficios (o es vacía o una
    inyección), devuelve ``SIN_CONTEXTO`` con ``fuentes=[]``.
    """
    return _obtener_cadena().responder(pregunta)
