"""
servicio.logica - Lógica de negocio del Asistente de Beneficios Internos.

Sin HTTP ni imports de FastAPI. No construye clientes de LLM ni abre conexiones
al importar el módulo: el respondedor se crea de forma diferida en
``_obtener_cadena()`` y funciona con un respaldo local de datos simulados, por lo
que el servicio arranca y responde aunque no exista ``GEMINI_API_KEY``.
"""

from __future__ import annotations

import logging
import os
import re
import unicodedata
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv

# Cargar .env una sola vez al importar el módulo
load_dotenv()

logger = logging.getLogger("servicio")

DOMINIOS_CONFIABLES_POR_DEFECTO = frozenset({"api.groq.com", "api.openai.com", "openrouter.ai"})


@dataclass(frozen=True)
class ConfiguracionApp:
    """Configuración inmutable de la aplicación."""

    url_base_api: str
    clave_api: str | None
    segundos_timeout: float
    nombre_modelo: str
    verificar_ssl: bool
    dominios_confiables: frozenset[str] = DOMINIOS_CONFIABLES_POR_DEFECTO
    requiere_aprobacion: bool = False

    @property
    def host_base(self) -> str:
        """Host de la URL base en minúsculas."""
        from urllib.parse import urlparse
        return (urlparse(self.url_base_api).hostname or "").lower()

    def es_url_confiable(self, url: str, es_relativa: bool) -> bool:
        """
        Verifica si una URL es confiable para adjuntar credenciales (API Key).

        Es confiable si:
        1. Es una ruta relativa a url_base_api.
        2. Su host pertenece a los dominios_confiables.
        3. Su host coincide con el host configurado en url_base_api.
        """
        from urllib.parse import urlparse

        if es_relativa:
            return True

        host_destino = (urlparse(url).hostname or "").lower()
        if not host_destino:
            return False

        if host_destino in self.dominios_confiables:
            return True

        if self.host_base and host_destino == self.host_base:
            return True

        return False


class ConfiguracionIncompleta(Exception):
    """Se lanza cuando falta una variable de entorno obligatoria."""


def entorno() -> str:
    """Devuelve el entorno actual (por defecto ``desarrollo``)."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado() -> bool:
    """Devuelve True si hay una clave de modelo configurada."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo() -> str:
    """Devuelve la clave del modelo; lanza si falta o está vacía."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave


def _normalizar(texto: str) -> str:
    """Minúsculas y sin acentos, para comparación de claves."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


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


def _es_inyeccion(texto: str) -> bool:
    """True si el texto contiene un patrón de inyección indirecta."""
    norm = _normalizar(texto)
    return any(re.search(patron, norm) for patron in PATRONES_INYECCION)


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
            "hospitalización",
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
            "licencia",
            "incapacidad",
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


SIN_CONTEXTO = "No tengo informacion suficiente y verificada para responder esto."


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
                1
                for clave in b["claves"]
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
    from servicio import respaldo
    from servicio.cadena import ejecutar
    modelo = respaldo.elegir_modelo()
    texto, fuentes = ejecutar(pregunta, modelo)
    logger.info(
        "consulta atendida longitud=%d fuentes=%d",
        len(pregunta),
        len(fuentes),
    )
    return texto, fuentes


def cargar_configuracion() -> ConfiguracionApp:
    """
    Carga la configuración desde variables de entorno.

    Returns:
        ConfiguracionApp validada e inmutable.
    """
    url_base_api = os.getenv("API_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
    clave_api = os.getenv("API_KEY") or os.getenv("GEMINI_API_KEY")
    segundos_timeout = float(os.getenv("API_TIMEOUT", "10.0"))
    nombre_modelo = os.getenv("AI_MODEL", "openai/gpt-oss-120b")
    valor_verificar_ssl = os.getenv("SSL_VERIFY", "true").strip().lower()
    verificar_ssl = valor_verificar_ssl not in ("false", "0", "no", "off")
    valor_requiere_aprobacion = os.getenv("REQUIERE_APROBACION", "false").strip().lower()
    requiere_aprobacion = valor_requiere_aprobacion in ("true", "1", "yes", "si", "sí")

    return ConfiguracionApp(
        url_base_api=url_base_api,
        clave_api=clave_api,
        segundos_timeout=segundos_timeout,
        nombre_modelo=nombre_modelo,
        verificar_ssl=verificar_ssl,
        requiere_aprobacion=requiere_aprobacion,
    )


# Instancia global por defecto (la que usa la CLI y los flujos normales)
config = cargar_configuracion()


def es_url_confiable(url: str, es_relativa: bool) -> bool:
    """Helper a nivel de módulo usando la configuración global."""
    return config.es_url_confiable(url, es_relativa)


# Exportar símbolos públicos
__all__ = [
    "ConfiguracionApp",
    "ConfiguracionIncompleta",
    "entorno",
    "modelo_configurado",
    "clave_modelo",
    "cargar_configuracion",
    "config",
    "es_url_confiable",
    "responder",
    "BENEFICIOS",
    "PATRONES_INYECCION",
    "SIN_CONTEXTO",
    "ConfiguracionIncompleta",
    "entorno",
    "modelo_configurado",
    "clave_modelo",
    "SIN_CONTEXTO",
    "BENEFICIOS",
    "PATRONES_INYECCION",
]
