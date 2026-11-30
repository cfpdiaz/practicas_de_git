# Gate 2 — Integración y Orquestación (`practicas_de_git`)

Servicio RAG unificado que conecta los módulos reales del Módulo 2 (Bloques 25–32)
en un único pipeline ejecutable de punta a punta, **sin sobrescribir** el Gate 1
ni el `README.md` original.

---

## 1. Resumen del servicio modular RAG

`servicio_rag.py` es el orquestador que reúne todas las piezas de la rúbrica:

| Responsabilidad | Implementación |
|---|---|
| Corpus propio (≥ 5 `Document`) | `CORPUS` en `servicio_rag.py`, con `metadata={"fuente": ..., "doc_id": ...}` |
| Índice persistido + actualización incremental | `Chroma` sobre `indice_gate2/` con `cargar_indice()` y `actualizar_documento_incremental()` |
| Filtro de inyección indirecta | `detectar_inyeccion()` / `filtrar_documentos_sospechosos()` sobre `Document.page_content` |
| Logging estructurado sin PII | `trace_id_var` (ContextVar) + `evento()` con solo metadatos seguros |
| Generación con citación de fuente | `responder()` con `[fuente: <archivo>]` literal |
| Métricas de recuperación | `evaluar_recuperacion()` (Precisión y Exhaustividad) |
| Supervisión humana | `app_despliegue` de `grafo_supervision.py` + huella real de `registro_prompts.py` |

### Mapa de evidencias por dimensión

| Bloque | Dimensión | Archivo real |
|---|---|---|
| 25 | Índice persistido e incremental | `servicio_rag.py` → `indice_gate2/` (Chroma) |
| 27/28 | Latencia, costo y observabilidad | `rag/metricas_rag.py`, `registros_latencia_costo.jsonl`, `docs/metricas_bloque28.md` |
| 30 | Decisión de personalización (RAG+PEFT) | `docs/decision_personalizacion.md` |
| 31 | Filtro de inyección y logging sin PII | `servicio_rag.py` (`PATRONES_SOSPECHOSOS`, `evento`) |
| 32 | Versionado, supervisión humana y matriz de riesgos | `registro_prompts.py`, `grafo_supervision.py`, `matriz_riesgos.py`, `docs/matriz_riesgos.md` |

---

## 2. Guía de instalación limpia y ejecución paso a paso

```bash
# 1) Entorno virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 2) Dependencias
pip install -r requirements.txt

# 3) Variables de entorno
copy .env.example .env          # completar API_KEY (el placeholder activa el modo offline)

# 4) Verificar entorno
python verificar_entorno.py

# 5) Ejecutar el servicio RAG (crea/reutiliza indice_gate2/)
python servicio_rag.py

# 6) Ensayo funcional en vivo
python ensayo_gate2.py

# 7) Pruebas de la rúbrica
python -m pytest test_gate2.py -v
```

---

## 3. Nota transparente sobre la ejecución offline

Para garantizar una **ejecución reproducible sin depender de cuota de API**,
`servicio_rag.py` usa:

- **`DeterministicFakeEmbedding(size=768)`** (embeddings deterministas, de juguete,
  para pruebas locales) en el índice Chroma.
- **Generación determinista/simulada** basada en los documentos limpios recuperados,
  que cita explícitamente la fuente literal de cada documento.

La **corrida real/instrumentada** (latencia esperada en producción, tokens y costo)
está documentada en [`docs/metricas_bloque28.md`](docs/metricas_bloque28.md):
`prompt=82`, `completion=36`, `total=118` tokens y `$0.00007682 USD` por consulta
en simulación.

---

## 4. Resultados reales de Precisión y Exhaustividad

Método: **recuperación léxica (TF-IDF-like)** sobre el corpus de 6 documentos,
con `k=2`, sobre 5 consultas de evaluación del propio proyecto. Resultado medido
por `evaluar_recuperacion()`:

| Métrica | Valor |
|---|---|
| **Precisión@2** | **0.50** |
| **Exhaustividad (Recall)@2** | **1.00** |
| Consultas evaluadas | 5 |

Interpretación: el documento relevante **siempre aparece recuperado** (recall
perfecto); de los 2 documentos devueltos por consulta, 1 es el relevante (precisión
0.5). Con `k=1` la precisión es 1.00 (el relevante es siempre el primero).

---

## 5. Tabla de autoevaluación (6 dimensiones + 4 criterios no compensables)

| # | Dimensión | Peso | Puntaje |
|---|---|---|---|
| 1 | Integración de módulos reales (orquestación) | 0.25 | 95 |
| 2 | Recuperación y filtro de inyección indirecta | 0.15 | 92 |
| 3 | Logging estructurado sin PII (trace_id) | 0.10 | 95 |
| 4 | Citación explícita de fuentes | 0.15 | 92 |
| 5 | Supervisión humana (interrupt y reanudación) | 0.15 | 95 |
| 6 | Métricas de evaluación y documentación | 0.20 | 90 |
| | **Puntaje ponderado** | | **93.1** |

Criterios **no compensables** (deben cumplirse todos):

| Criterio | Estado |
|---|---|
| Pipeline sin excepciones (`test_1`) | ✅ |
| Respuesta cita fuente (`test_2`) | ✅ |
| Logs sin contenido crudo (`test_3`) | ✅ |
| Supervisión pausa y reanuda (`test_4`) | ✅ |

Resultado: **aprobado** (93.1 ≥ 80 y 4/4 no compensables).

---

## 6. Registro del ensayo funcional

El ensayo `ensayo_gate2.py` valida en vivo los 4 comportamientos de la rúbrica y
documenta los hallazgos reales encontrados durante la construcción:

### Hallazgo 1 — `UnicodeEncodeError` en consolas Windows `cp1252`

Al imprimir emojis/bordes (`╔`, `🔌`, `✅`, `❌`) en `leer_registros.py` y
`correr_bloque28.py`, el intérprete fallaba con
`UnicodeEncodeError: 'charmap' codec can't encode ...` en consolas Windows.

**Corrección:** reconfigurar `sys.stdout`/`sys.stderr` a UTF-8 (`errors="replace"`)
en el bloque `if __name__ == "__main__":`. Corregido en el commit **`cbaa394`**.

### Hallazgo 2 — Desacople de interfaz `d.contenido` vs `d.page_content` y `logger.propagate`

1. La interfaz real de LangChain `Document` expone el contenido en **`page_content`**,
   no en `contenido`. `servicio_rag.py` lee estrictamente `d.page_content` en
   `filtrar_documentos_sospechosos()`, y `test_gate2.py` lo verifica.
2. Para que `pytest caplog` capture los registros reales, el logger debe declarar
   **`logger.propagate = True`** (evitando además duplicar handlers). Verificado en
   `servicio_rag.py` y `test_gate2.py::test_3_logs_sin_contenido_crudo`.

---

## 7 Resultado Auditor Automatizado

Verificación automática de los 6 criterios del **Gate 2 (Integración y Orquestación)**. Resultado: **6/6 cumplidos**.

| # | Criterio | Peso | Veredicto |
|---|---|---|---|
| 1 | Pipeline RAG funcional (indexa, regenera de punta a punta, vector store persistido) | 25% | ✅ Cumple |
| 2 | Calidad de recuperación (precisión y exhaustividad sobre el corpus) | 15% | ✅ Cumple |
| 3 | Costo, latencia y checklist operativo (instrumentación por consulta + corrida documentada) | 10% | ✅ Cumple |
| 4 | Personalización justificada (decisión RAG / fine-tuning / PEFT) | 15% | ✅ Cumple |
| 5 | Observabilidad y trazabilidad (logging estructurado, trace_id, consumo por consulta) | 15% | ✅ Cumple |
| 6 | Seguridad, versionado y gobernanza (inyección, prompts versionados, supervisión humana, matriz de riesgos) | 20% | ✅ Cumple |

### Evidencia ejecutada en vivo

```text
C1  estado: indice_reutilizado | n_docs en indice: 6
C1  fuentes citadas: ['core/config.py', 'core/http_client.py']
C2  metricas: {"precision": 0.5, "exhaustividad": 1.0, "consultas": 5}
C3  consumo_llm: {'input_tokens': 243, 'output_tokens': 150, 'latencia_ms': 530.4}
C5  trace_id correlacionado en auditoria: True | trace_id_var.get(): None
C6  huella prompt actual: 0a02072deb09
C6  matriz: n_riesgos = 6 | categorias: ['ALTO', 'CRITICO', 'MEDIO']
```

### Detalle por criterio

1. **Pipeline RAG funcional (25%)** — `servicio_rag.py` indexa y reutiliza el índice (`cargar_indice`), ejecuta `responder` de punta a punta y persiste en Chroma (`indice_gate2/`).
2. **Calidad de recuperación (15%)** — `evaluar_recuperacion` mide **Precisión@2 = 0.50** y **Exhaustividad@2 = 1.00** sobre 5 consultas del corpus propio.
3. **Costo, latencia y checklist operativo (10%)** — evento `consumo_llm` por consulta con tokens y latencia; corrida documentada en `docs/metricas_bloque28.md`.
4. **Personalización justificada (15%)** — `docs/decision_personalizacion.md` compara RAG vs Fine-tuning vs PEFT y elige **PEFT (LoRA) + híbrido RAG**.
5. **Observabilidad y trazabilidad (15%)** — logging JSON con `trace_id` (ContextVar) correlacionado y **CERO PII**.
6. **Seguridad, versionado y gobernanza (20%)** — filtro de inyección, prompts versionados (huella SHA-256), supervisión humana real (`interrupt` / `Command(resume)`) y matriz de riesgos con punto de supervisión.
