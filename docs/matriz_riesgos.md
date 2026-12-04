# Matriz de Riesgos Cuantificada (Bloque 32)

Puntaje = probabilidad × impacto (escala 1–5). Categorías: `CRITICO >= 15`, `ALTO >= 9`, `MEDIO >= 4`, `BAJO < 4`.

| ID | Riesgo | P | I | Puntaje | Categoría (Severidad) | Al límite | Mitigación | Punto de supervisión humana |
|---|---|---|---|---|---|---|---|---|
| R2 | exfiltracion de la API Key a un host no confiable | 4 | 5 | 20 | CRITICO | No | core/config.py (es_url_confiable) + core/api.py (anti-exfiltracion del header Authorization) | es_url_confiable (core/config.py) |
| R1 | inyeccion indirecta via documentos RAG | 4 | 4 | 16 | CRITICO | Sí | grafo_supervision.py + core/supervision_humana.py (Bloque 32): interrupt de LangGraph antes de usar el documento | grafo_supervision.py (Bloque 32) |
| R7 | fuga de datos personales (PII) en los logs de auditoria | 3 | 4 | 12 | ALTO | Sí | servicio_rag.py (evento) registra solo pregunta_sha256 y pregunta_len, nunca el contenido crudo | test_gate2.py::test_3_logs_sin_contenido_crudo |
| R3 | prompt de sistema sin versionar ni auditar | 3 | 3 | 9 | ALTO | Sí | registro_prompts.py + prompts/versionado.py (Bloque 31/32): huella SHA-256 y diff | registro_prompts.py (Bloque 32) |
| R4 | respuesta JSON fuera del contrato (claves o enums invalidos) | 3 | 3 | 9 | ALTO | Sí | core/schemas.py (validar_respuesta_api) con reintento/fallback | validar_respuesta_api (core/schemas.py) |
| R5 | deriva del modelo sin reevaluacion de consistencia | 2 | 3 | 6 | MEDIO | Sí | docs/decision_personalizacion.md (Bloque 30) + prompts/test_consistencia.py | — |
| R6 | agotamiento de cuota / rate limit (HTTP 429) | 3 | 2 | 6 | MEDIO | Sí | core/http_client.py + core/resiliencia.py (Bloque 28): reintentos con backoff | — |
| R8 | respuesta generada sin citar fuente verificable | 2 | 3 | 6 | MEDIO | Sí | servicio_rag.py (responder) cita [fuente: ...] literal de cada documento recuperado | — |
