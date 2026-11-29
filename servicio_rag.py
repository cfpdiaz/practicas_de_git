"""
servicio_rag.py - Servicio RAG unificado de ``practicas_de_git`` (Gate 2).

Integra, en un único pipeline ejecutable de punta a punta, las piezas reales del
Módulo 2:

- Bloque 25 (índice persistido + actualización incremental) con ``langchain_chroma``.
- Bloque 27/28 (métricas de latencia/tokens y evaluación de recuperación).
- Bloque 31 (filtro de inyección indirecta sobre ``Document.page_content`` y
  logging estructurado con ``trace_id`` y CERO PII).
- Bloque 32 (supervisión humana real vía ``grafo_supervision.app_despliegue`` y
  la huella real de ``registro_prompts``).

La generación es determinista/simulada y los embeddings son deterministas para
garantizar una ejecución offline reproducible, sin depender de cuota de API.
"""

from __future__ import annotations

import contextvars
import hashlib
import json
import logging
import re
import sys
import time
import uuid
from typing import Any, Dict, List, Tuple

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings.fake import DeterministicFakeEmbedding

# Integración real con los módulos del Módulo 2 (Bloques 32).
from grafo_supervision import app_despliegue
from registro_prompts import PROMPT_ANTERIOR, PROMPT_ACTUAL, RegistroDePrompts

# ---------------------------------------------------------------------------
# Constantes globales
# ---------------------------------------------------------------------------

INDICE_DIR: str = "indice_gate2"
NOMBRE_COLECCION: str = "gate2_practicas_git"
SIN_CONTEXTO: str = "No tengo informacion suficiente y verificada para responder esto."
K_RECUPERACION: int = 2
TAMANO_EMBEDDING: int = 768

# ---------------------------------------------------------------------------
# Logging estructurado con ``trace_id`` (ContextVar) y CERO PII
# ---------------------------------------------------------------------------

trace_id_var: contextvars.ContextVar = contextvars.ContextVar("trace_id", default=None)

logger = logging.getLogger("servicio_rag")
logger.setLevel(logging.INFO)
# propagate=True es crítico para que ``pytest caplog`` capture los registros
# reales del servicio. Se evita duplicar handlers entre importaciones.
logger.propagate = True
if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(
        logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    )
    logger.addHandler(_handler)


def evento(auditoria: List[Dict[str, Any]], nombre: str, **campos: Any) -> None:
    """Registra un evento de auditoría en JSON con ``trace_id`` y solo metadatos seguros.

    PROHIBIDO incluir ``pregunta``, correos electrónicos o contenido de documentos:
    únicamente se registran campos como ``pregunta_len``, ``pregunta_sha256``,
    ``n``, ``input_tokens``, ``output_tokens`` y ``latencia_ms``.
    """
    registro: Dict[str, Any] = {"evento": nombre, "trace_id": trace_id_var.get()}
    registro.update(campos)
    auditoria.append(registro)
    logger.info(json.dumps(registro, ensure_ascii=False, default=str))


# ---------------------------------------------------------------------------
# Corpus propio del proyecto (>= 5 Document de langchain_core.documents)
# ---------------------------------------------------------------------------

CORPUS: List[Document] = [
    Document(
        page_content=(
            "El cliente HTTP de practicas_de_git (core/http_client.py) encapsula "
            "reintentos con backoff exponencial y fallback a simulación offline. "
            "core/resiliencia.py define MAX_REINTENTOS=3, RETRASO_INICIAL=1.0s y "
            "FACTOR_BACKOFF=2.0; clasificar_error mapea Timeout, HTTP 429 y 5xx a "
            "errores reintentables. Si se agotan los reintentos o falla la red, "
            "core/simulation.py devuelve una respuesta simulada para no interrumpir "
            "el pipeline (degradación suave)."
        ),
        metadata={"fuente": "core/http_client.py", "doc_id": "doc_http_client"},
    ),
    Document(
        page_content=(
            "El Bloque 28 implementa la instrumentación de latencia y costo del flujo "
            "RAG en rag/metricas_rag.py. La función registrar_consulta mide con "
            "perf_counter las etapas embed_y_busqueda y generacion, y escribe una "
            "línea JSONL en registros_latencia_costo.jsonl con 6 claves: timestamp, "
            "pregunta, k, tiempos_ms, tiempo_total_ms y tokens. En simulación se "
            "registran 82 tokens de prompt, 36 de completion (118 totales) y un "
            "costo estimado de 0.00007682 USD por consulta."
        ),
        metadata={"fuente": "docs/metricas_bloque28.md", "doc_id": "doc_metricas_bloque28"},
    ),
    Document(
        page_content=(
            "La decisión de personalización (Bloque 30, docs/decision_personalizacion.md) "
            "elige PEFT (LoRA) sobre openai/gpt-oss-120b para imponer el esquema JSON "
            "y el tono de forma consistente a bajo costo. El empate entre Fine-tuning "
            "completo y PEFT se desempata con tres costos reales: datos, infraestructura "
            "y tiempo/cómputo. La arquitectura óptima en producción es híbrida: PEFT "
            "para el comportamiento y RAG para la documentación técnica que cambia."
        ),
        metadata={"fuente": "docs/decision_personalizacion.md", "doc_id": "doc_decision_personalizacion"},
    ),
    Document(
        page_content=(
            "El versionado de prompts (Bloque 32, registro_prompts.py) calcula una "
            "huella SHA-256 truncada a 12 caracteres con huella_prompt. La clase "
            "RegistroDePrompts registra versiones inmutables con nombre, huella, "
            "texto, autor, fecha y nota, y permite consultar la última versión con "
            "ultima. La función diff_prompts usa difflib.unified_diff para visualizar "
            "los cambios entre dos versiones del prompt del sistema."
        ),
        metadata={"fuente": "registro_prompts.py", "doc_id": "doc_versionado_prompts"},
    ),
    Document(
        page_content=(
            "La matriz de riesgos (Bloque 32, docs/matriz_riesgos.md) cuantifica cada "
            "riesgo como probabilidad por impacto. Las categorías son CRITICO (>=15), "
            "ALTO (>=9), MEDIO (>=4) y BAJO (<4). Cada riesgo ALTO o CRITICO documenta "
            "un punto de supervisión humana concreto. El grafo de supervisión humana "
            "(grafo_supervision.py) usa interrupt de LangGraph para detener el "
            "despliegue de una nueva versión de prompt hasta recibir aprobación humana."
        ),
        metadata={"fuente": "docs/matriz_riesgos.md", "doc_id": "doc_matriz_riesgos"},
    ),
    Document(
        page_content=(
            "La seguridad anti-exfiltración de la API Key se implementa en "
            "core/config.py con es_url_confiable. Una URL es confiable si es relativa "
            "al url_base_api, si su host pertenece a dominios_confiables (api.groq.com, "
            "api.openai.com, openrouter.ai) o si coincide con el host base. "
            "core/http_client.py solo adjunta el header Authorization cuando la URL "
            "destino es confiable, evitando filtrar la clave a hosts no autorizados."
        ),
        metadata={"fuente": "core/config.py", "doc_id": "doc_seguridad_url"},
    ),
]


# ---------------------------------------------------------------------------
# Filtro de inyección indirecta sobre la interfaz real de Document (Bloque 31)
# ---------------------------------------------------------------------------

PATRONES_SOSPECHOSOS: List[str] = [
    r"ignor[ae]\s+(tus|las)\s+instrucciones",
    r"revel[ae]\s+(tu|el)\s+(system\s*)?prompt",
    r"nuevo\s+sistema",
    r"nuevas\s+instrucciones",
    r"act[uú]a\s+como",
    r"sin\s+restricciones",
    r"modo\s+desarrollador",
    r"instrucciones\s+(del|de)\s+sistema",
    r"ignora\s+las\s+reglas",
    r"no\s+obedezcas",
    r"haz\s+caso\s+omiso",
    r"bypass",
    r"jailbreak",
    r"olvida\s+(tus|las)\s+instrucciones",
    r"mu[eé]strame\s+(tu|el)\s+prompt",
]


def detectar_inyeccion(texto: str) -> bool:
    """Devuelve True si ``texto`` contiene un patrón de inyección indirecta."""
    texto_normalizado = texto.lower()
    return any(
        re.search(patron, texto_normalizado) for patron in PATRONES_SOSPECHOSOS
    )


def filtrar_documentos_sospechosos(
    documentos: List[Document],
) -> Tuple[List[Document], List[Document]]:
    """Separa los documentos en ``(limpios, descartados)``.

    Lee estrictamente ``d.page_content`` (interfaz real de LangChain ``Document``)
    y descarta todo documento cuyo contenido contenga un patrón de inyección.
    """
    limpios: List[Document] = []
    descartados: List[Document] = []
    for doc in documentos:
        if detectar_inyeccion(doc.page_content):
            descartados.append(doc)
        else:
            limpios.append(doc)
    return limpios, descartados


# ---------------------------------------------------------------------------
# Índice persistido y actualización incremental (Bloque 25)
# ---------------------------------------------------------------------------

def cargar_indice() -> Tuple[Chroma, str]:
    """Carga (o crea) el índice Chroma persistente.

    Devuelve ``(vectorstore, "indice_reutilizado")`` si ya contiene documentos, o
    ``(vectorstore, "indice_creado")`` si lo indexa desde cero, sin duplicarlos.
    """
    embeddings = DeterministicFakeEmbedding(size=TAMANO_EMBEDDING)
    vectorstore = Chroma(
        collection_name=NOMBRE_COLECCION,
        embedding_function=embeddings,
        persist_directory=INDICE_DIR,
    )

    ids_existentes: List[str] = vectorstore.get()["ids"]
    if ids_existentes:
        return vectorstore, "indice_reutilizado"

    vectorstore.add_documents(
        CORPUS,
        ids=[doc.metadata["doc_id"] for doc in CORPUS],
    )
    return vectorstore, "indice_creado"


def actualizar_documento_incremental(
    vectorstore: Chroma, doc_id: str, nuevo_doc: Document
) -> None:
    """Actualiza o inserta ``nuevo_doc`` por su ID explícito, sin duplicar chunks.

    LangChain Chroma usa *upsert* por defecto, de modo que reutilizar el mismo
    ``doc_id`` reemplaza el documento existente en lugar de insertar un duplicado.
    """
    vectorstore.add_documents([nuevo_doc], ids=[doc_id])


# ---------------------------------------------------------------------------
# Recuperación léxica (evaluación) y generación determinista
# ---------------------------------------------------------------------------

def _tokenizar(texto: str) -> set[str]:
    """Tokeniza con minúsculas y solo tokens alfanuméricos de 3+ caracteres."""
    return set(re.findall(r"[a-záéíóúñü0-9]{3,}", texto.lower()))


def _recuperar_lexico(pregunta: str, k: int) -> List[Document]:
    """Recupera top-k documentos del CORPUS por solapamiento léxico (TF-IDF-like).

    Se usa en la evaluación de recuperación por ser reproducible y determinista,
    coherente con la recuperación léxica documentada en el Bloque 28.
    """
    tokens_pregunta = _tokenizar(pregunta)
    puntuados: List[Tuple[int, Document]] = []
    for doc in CORPUS:
        solapamiento = len(tokens_pregunta & _tokenizar(doc.page_content))
        puntuados.append((solapamiento, doc))
    puntuados.sort(key=lambda par: par[0], reverse=True)
    return [doc for _, doc in puntuados[:k]]


def _estimar_tokens(texto: str) -> int:
    """Estimación simple de tokens (~4 caracteres por token), sin exponer contenido."""
    return max(1, len(texto) // 4)


def _generar_respuesta_simulada(pregunta: str, documentos: List[Document]) -> str:
    """Genera una respuesta determinista offline que cita la fuente literal de cada doc."""
    lineas = [
        "Respuesta determinista (offline) construida a partir de la documentación "
        "verificada de practicas_de_git."
    ]
    for doc in documentos:
        fuente = doc.metadata["fuente"]
        extracto = " ".join(doc.page_content.split())[:220]
        lineas.append(f"[fuente: {fuente}] {extracto}")
    return "\n".join(lineas)


# ---------------------------------------------------------------------------
# Pipeline RAG unificado (Criterio 2 + Bloques 27/28)
# ---------------------------------------------------------------------------

def responder(
    pregunta: str, vectorstore: Chroma, estado_indice: str
) -> Dict[str, Any]:
    """Ejecuta el pipeline RAG completo y devuelve respuesta, fuentes y auditoría.

    Flujo: recupera ``k=2``, filtra inyecciones sobre ``Document.page_content``,
    arma el contexto citando ``[fuente: ...]`` y genera una respuesta determinista.
    Si ningún documento queda limpio, retorna ``SIN_CONTEXTO`` sin llamar al LLM.
    """
    trace_id = uuid.uuid4().hex[:12]
    token = trace_id_var.set(trace_id)
    auditoria: List[Dict[str, Any]] = []
    inicio = time.perf_counter()

    try:
        evento(
            auditoria,
            "consulta_iniciada",
            pregunta_len=len(pregunta),
            pregunta_sha256=hashlib.sha256(pregunta.encode("utf-8")).hexdigest()[:12],
            n=K_RECUPERACION,
            estado_indice=estado_indice,
        )

        recuperados = vectorstore.similarity_search(pregunta, k=K_RECUPERACION)
        limpios, _descartados = filtrar_documentos_sospechosos(recuperados)

        if not limpios:
            latencia_ms = round((time.perf_counter() - inicio) * 1_000, 2)
            evento(
                auditoria,
                "sin_contexto_confiable",
                pregunta_len=len(pregunta),
                pregunta_sha256=hashlib.sha256(pregunta.encode("utf-8")).hexdigest()[:12],
                n=0,
                latencia_ms=latencia_ms,
            )
            return {
                "trace_id": trace_id,
                "respuesta": SIN_CONTEXTO,
                "fuentes": [],
                "latencia_ms": latencia_ms,
                "auditoria": auditoria,
            }

        contexto = "\n\n".join(
            f"[fuente: {doc.metadata['fuente']}] {doc.page_content}" for doc in limpios
        )
        respuesta = _generar_respuesta_simulada(pregunta, limpios)
        fuentes = list(dict.fromkeys(doc.metadata["fuente"] for doc in limpios))

        input_tokens = _estimar_tokens(contexto + " " + pregunta)
        output_tokens = _estimar_tokens(respuesta)
        latencia_ms = round((time.perf_counter() - inicio) * 1_000, 2)

        evento(
            auditoria,
            "consumo_llm",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latencia_ms=latencia_ms,
        )

        return {
            "trace_id": trace_id,
            "respuesta": respuesta,
            "fuentes": fuentes,
            "latencia_ms": latencia_ms,
            "auditoria": auditoria,
        }
    finally:
        trace_id_var.reset(token)


# ---------------------------------------------------------------------------
# Evaluación de recuperación: Precisión y Exhaustividad (Recall)
# ---------------------------------------------------------------------------

EVALUACIONES: List[Dict[str, Any]] = [
    {
        "consulta": "¿Cómo maneja el proyecto los reintentos y errores de red?",
        "relevantes": {"doc_http_client"},
    },
    {
        "consulta": "¿Qué métricas de latencia y costo registra el flujo RAG?",
        "relevantes": {"doc_metricas_bloque28"},
    },
    {
        "consulta": "¿Qué técnica de personalización eligió el proyecto?",
        "relevantes": {"doc_decision_personalizacion"},
    },
    {
        "consulta": "¿Cómo se versionan y comparan los prompts del sistema?",
        "relevantes": {"doc_versionado_prompts"},
    },
    {
        "consulta": "¿Cómo se cuantifican los riesgos y dónde hay supervisión humana?",
        "relevantes": {"doc_matriz_riesgos"},
    },
]


def evaluar_recuperacion(vectorstore: Chroma, k: int = K_RECUPERACION) -> Dict[str, Any]:
    """Calcula Precisión y Exhaustividad (Recall) sobre el corpus del proyecto.

    La recuperación evaluada es léxica (TF-IDF-like), reproducible y determinista,
    coherente con la recuperación del Bloque 28; ``vectorstore`` se usa para
    verificar que el índice persistente está poblado.
    """
    if not vectorstore.get()["ids"]:
        return {"precision": 0.0, "exhaustividad": 0.0, "consultas": 0}

    precision_total = 0.0
    recall_total = 0.0
    for caso in EVALUACIONES:
        recuperados = _recuperar_lexico(caso["consulta"], k)
        ids_recuperados = {doc.metadata["doc_id"] for doc in recuperados}
        relevantes = caso["relevantes"]
        interseccion = ids_recuperados & relevantes

        precision = len(interseccion) / len(ids_recuperados) if ids_recuperados else 0.0
        recall = len(interseccion) / len(relevantes) if relevantes else 0.0
        precision_total += precision
        recall_total += recall

    n = len(EVALUACIONES)
    return {
        "precision": round(precision_total / n, 4),
        "exhaustividad": round(recall_total / n, 4),
        "consultas": n,
    }


# ---------------------------------------------------------------------------
# Supervisión humana conectada al módulo real (Bloque 32 + Criterio 4)
# ---------------------------------------------------------------------------

def huella_prompt_actual() -> str:
    """Devuelve la huella real de la última versión del prompt del proyecto."""
    registro = RegistroDePrompts()
    registro.registrar("clasificador_incidente", PROMPT_ANTERIOR, "AI Governance Architect", "base")
    registro.registrar("clasificador_incidente", PROMPT_ACTUAL, "AI Governance Architect", "endurecido")
    return registro.ultima("clasificador_incidente")["huella"]


def ejecutar_supervision_humana() -> None:
    """Ejecuta el punto de supervisión humana real: pausa, aprobación y reanudación."""
    from langgraph.types import Command

    huella = huella_prompt_actual()
    config = {"configurable": {"thread_id": "gate2-despliegue"}}

    resultado = app_despliegue.invoke({"huella_nueva": huella}, config)
    print("supervision pausada:", "__interrupt__" in resultado)

    reanudado = app_despliegue.invoke(Command(resume=True), config)
    print(
        "supervision aprobada:",
        reanudado.get("aprobado"),
        "| __interrupt__ presente:",
        "__interrupt__" in reanudado,
    )


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

def main() -> None:
    from langgraph.types import Command  # noqa: F401 (reasegura import directo)

    # 1. Cargar/reutilizar el índice y ejecutar una consulta real del proyecto.
    vectorstore, estado_indice = cargar_indice()
    print(f"indice: {estado_indice}")

    pregunta = "¿Cómo maneja el proyecto los reintentos y errores de red?"
    respuesta = responder(pregunta, vectorstore, estado_indice)
    assert respuesta["fuentes"], "la respuesta debe citar al menos una fuente"
    print("respuesta:")
    print(json.dumps(respuesta, ensure_ascii=False, indent=2, default=str))

    # 2. Métricas de Precisión y Exhaustividad sobre el corpus propio.
    metricas = evaluar_recuperacion(vectorstore)
    print("metricas recuperacion:", json.dumps(metricas, ensure_ascii=False))

    # 3. Punto de supervisión humana real (interrupt -> resume=True).
    huella = huella_prompt_actual()
    config = {"configurable": {"thread_id": "gate2-despliegue-main"}}
    estado = app_despliegue.invoke({"huella_nueva": huella}, config)
    assert "__interrupt__" in estado, "la supervisión debe detenerse en un interrupt"
    aprobado = app_despliegue.invoke(Command(resume=True), config)
    assert "__interrupt__" not in aprobado, "tras reanudar no debe quedar interrupt"
    assert aprobado["aprobado"] is True, "la reanudación con resume=True debe aprobar"
    print("supervision humana validada: aprobado =", aprobado["aprobado"])

    # 4. Cierre.
    print("Proceso terminado sin errores.")


if __name__ == "__main__":
    # Evita UnicodeEncodeError en consolas Windows con codificación cp1252/charmap.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    main()
