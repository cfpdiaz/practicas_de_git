"""
prompts/versionado.py - Sistema de versionado y auditoría de prompts con difflib.

Permite registrar versiones inmutables de prompts de sistema en
`prompts/historial_prompts.json`, garantizando:
- Identificador semántico de versión (ej. '1.0.0', '1.1.0').
- Integridad criptográfica mediante SHA-256 sobre el texto del prompt.
- Metadata completa de gobernanza (modelo, parámetros, nota de cambio, autor, timestamp UTC).
- Inspección de diferencias línea por línea mediante `difflib.unified_diff`.
"""

from datetime import datetime, timezone
import difflib
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

RUTA_HISTORIAL_DEFAULT = Path(__file__).resolve().parent / "historial_prompts.json"


def calcular_hash_sha256(texto: str) -> str:
    """Calcula el hash SHA-256 del texto de un prompt."""
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


class DiffResultado(list):
    """
    Lista de líneas generadas por difflib.unified_diff con soporte
    transparente para operaciones de cadena (__str__, .texto).
    """

    def __str__(self) -> str:
        return "".join(self)

    @property
    def texto(self) -> str:
        return "".join(self)


def cargar_historial(ruta_historial: Optional[Union[str, Path]] = None) -> List[Dict[str, Any]]:
    """Carga la lista de versiones desde el archivo de historial JSON."""
    ruta = Path(ruta_historial) if ruta_historial else RUTA_HISTORIAL_DEFAULT
    if not ruta.exists():
        return []

    try:
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

    if isinstance(datos, list):
        return datos
    if isinstance(datos, dict):
        if "versiones" in datos and isinstance(datos["versiones"], list):
            return datos["versiones"]
        # Si es un mapa versión -> datos
        lista = []
        for k, v in datos.items():
            if isinstance(v, dict):
                item = dict(v)
                if "version" not in item:
                    item["version"] = k
                lista.append(item)
        return lista

    return []


def guardar_historial(
    versiones: List[Dict[str, Any]],
    ruta_historial: Optional[Union[str, Path]] = None,
) -> None:
    """Guarda la lista de versiones en el archivo de historial JSON."""
    ruta = Path(ruta_historial) if ruta_historial else RUTA_HISTORIAL_DEFAULT
    ruta.parent.mkdir(parents=True, exist_ok=True)
    payload = {"versiones": versiones}
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def registrar_version(
    version: str,
    texto: str,
    modelo: str = "openai/gpt-oss-120b",
    parametros: Optional[Dict[str, Any]] = None,
    nota_cambio: str = "",
    autor: str = "AI Governance Architect",
    timestamp: Optional[str] = None,
    ruta_historial: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Registra una nueva versión de prompt en el historial JSON.

    Calcula automáticamente el hash SHA-256 del texto y añade la estampa temporal UTC.
    Si la versión ya existe, actualiza el registro conservando la consistencia.
    """
    hash_sha256 = calcular_hash_sha256(texto)
    ts = timestamp or datetime.now(timezone.utc).isoformat()
    params = parametros or {
        "temperature": 0.0,
        "response_format": {"type": "json_object"},
    }

    registro: Dict[str, Any] = {
        "version": version,
        "hash_sha256": hash_sha256,
        "texto": texto,
        "modelo": modelo,
        "parametros": params,
        "nota_cambio": nota_cambio,
        "autor": autor,
        "timestamp": ts,
    }

    historial = cargar_historial(ruta_historial)
    actualizado = False
    for i, item in enumerate(historial):
        if item.get("version") == version:
            historial[i] = registro
            actualizado = True
            break
    if not actualizado:
        historial.append(registro)

    guardar_historial(historial, ruta_historial)
    return registro


def obtener_version(
    version: str,
    ruta_historial: Optional[Union[str, Path]] = None,
) -> Optional[Dict[str, Any]]:
    """Obtiene el registro correspondiente a una versión dada."""
    historial = cargar_historial(ruta_historial)
    for item in historial:
        if item.get("version") == version:
            return item
    return None


def comparar_versiones(
    v1: str,
    v2: str,
    ruta_historial: Optional[Union[str, Path]] = None,
    como_texto: bool = False,
) -> Union[DiffResultado, str]:
    """
    Compara dos versiones registradas usando difflib.unified_diff.

    Devuelve un DiffResultado (iterable línea por línea y convertible a str).
    Si como_texto=True, devuelve directamente el string con el diff.
    """
    reg1 = obtener_version(v1, ruta_historial)
    reg2 = obtener_version(v2, ruta_historial)

    if not reg1:
        raise ValueError(f"La versión '{v1}' no fue encontrada en el historial.")
    if not reg2:
        raise ValueError(f"La versión '{v2}' no fue encontrada en el historial.")

    texto1 = reg1.get("texto", "")
    texto2 = reg2.get("texto", "")

    lineas1 = texto1.splitlines(keepends=True)
    lineas2 = texto2.splitlines(keepends=True)

    # Asegurar que la última línea termine en salto de línea para diff prolijo
    if lineas1 and not lineas1[-1].endswith("\n"):
        lineas1[-1] += "\n"
    if lineas2 and not lineas2[-1].endswith("\n"):
        lineas2[-1] += "\n"

    diff_gen = difflib.unified_diff(
        lineas1,
        lineas2,
        fromfile=f"prompt_v{v1}.txt",
        tofile=f"prompt_v{v2}.txt",
        lineterm="\n",
    )

    resultado = DiffResultado(diff_gen)
    return resultado.texto if como_texto else resultado
