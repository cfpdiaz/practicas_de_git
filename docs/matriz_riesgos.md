# Matriz de Riesgos Cuantificada (Bloque 32)

Puntaje = probabilidad × impacto (escala 1–5). Categorías: `CRITICO >= 15`, `ALTO >= 9`, `MEDIO >= 4`, `BAJO < 4`.

| Riesgo | P | I | Puntaje | Categoría | Al límite | Punto de supervisión | Mitigación |
|---|---|---|---|---|---|---|---|
| exfiltracion_api_key | 4 | 5 | 20 | CRITICO | No | es_url_confiable (core/config.py) + anti-exfiltracion en enviar_peticion | Validación de dominio confiable y filtrado del header Authorization |
| inyeccion_indirecta_rag | 4 | 4 | 16 | CRITICO | Sí | core/supervision_humana.py (interrupt de LangGraph) | Aprobación humana antes de usar el documento recuperado |
| json_fuera_de_contrato | 3 | 3 | 9 | ALTO | Sí | core/schemas.py (validar_respuesta_api) | Validación estricta de esquema + reintento/fallback |
| rate_limit_429 | 3 | 2 | 6 | MEDIO | Sí | — | Reintentos con backoff exponencial (core/resiliencia.py) |
| fallo_red | 2 | 2 | 4 | MEDIO | Sí | — | Fallback a simulación offline (core/http_client.py) |
| riesgo_contraste | 1 | 1 | 1 | BAJO | No | — | Ninguna (demuestra el piso de la escala) |
