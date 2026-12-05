# Ficha de Diseño Funcional — Asistente de Beneficios Internos

## 1. Problema de negocio

El personal nuevo de los equipos de Frontend y Producto no encuentra respuestas claras sobre sus beneficios internos (seguro de salud, días libres, teletrabajo y bonos) durante sus primeras semanas. Hoy esas consultas dependen de escribir a Recursos Humanos y esperar entre cuatro y veinticuatro horas por una respuesta. Se estima que cada persona pierde ocho horas en su primer mes, con una estimación de 12.000 dólares al año para una cohorte de 30 personas de nuevo ingreso. El resultado esperado es reducir a menos de un minuto el tiempo para obtener una respuesta verificable y con fuente.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales
- RF-01: Responder consultas sobre seguro de salud, días libres, teletrabajo y bonos.
- RF-02: Citar la fuente documental verificable de cada respuesta.
- RF-03: Indicar explícitamente cuándo no hay información verificable, en lugar de inventar una respuesta.
- RF-04: Aceptar preguntas en lenguaje natural en español.

### Requerimientos no funcionales
- RNF-01: Latencia p95 inferior a 1,5 segundos por consulta; prueba: medir `latencia_ms` con `perf_counter` en 100 consultas.
- RNF-02: Disponibilidad del 99% en horario laboral; prueba: monitoreo de uptime durante 30 días consecutivos.
- RNF-03: Cero datos personales (PII) en logs; prueba: `pytest test_gate2.py::test_3_logs_sin_contenido_crudo`.

### Alcance

Imprescindible:
- RF-01
- RF-02
- RF-03
- RF-04

Deseable:
- Notificaciones proactivas de fechas límite de beneficios.

Fuera de alcance:
- Gestión de nómina y firma de documentos contractuales (motivo: requiere sistemas y datos reales de RRHH, fuera del MVP).

## 3. Arquitectura de la solución

Diagrama: docs/diagrama_arquitectura.png

### Decisiones de arquitectura

| Componente | Decisión |
|---|---|
| Modelo | Generación de la respuesta final sobre el prompt armado |
| Chroma | Vector store persistido (volumen) con la base de conocimiento de beneficios |
| Orquestacion | Coordina recuperación, prompt y respuesta |
| FastAPI | API de entrada que expone el servicio y valida el HTTP |
| Docker | Empaqueta FastAPI + Orquestacion + Chroma; la clave se inyecta desde `.env` al arrancar |

### Flujo de datos

1. Usuario → FastAPI: `pregunta`.
2. FastAPI → Orquestacion: `consulta`.
3. Orquestacion → Chroma: `busqueda`.
4. Chroma → Orquestacion: `fragmentos con fuente`.
5. Orquestacion → Modelo: `prompt`.
6. Modelo → Orquestacion: `respuesta`.
7. Orquestacion → FastAPI: `JSON`.
8. FastAPI → Usuario: `respuesta y fuentes`.
9. `.env` → Docker: `clave, al arrancar`.

### Seguridad y gobernanza

- `trace_id` correlacionado en cada evento de auditoría.
- Sin PII en logs (solo `pregunta_sha256` y `pregunta_len`).
- La clave de API vive en `.env` y se inyecta al arrancar el contenedor (nunca en la imagen).
- `Chroma` usa un volumen persistido para no perder el índice entre reinicios.

## 4. Criterios de aceptación

- CA-01 (RF-01): una consulta sobre seguro de salud responde con la cobertura en menos de "5" segundos.
- CA-02 (RF-02): la respuesta incluye al menos una cita con "fuente" verificable no vacía.
- CA-03 (RF-03): una consulta fuera de la documentación de beneficios devuelve falta de respaldo y "fuentes" vacía.
- CA-04 (RF-04): una pregunta redactada en "español" produce una respuesta coherente en el mismo idioma.
- CA-05 (RNF-01): la latencia p95 de 100 consultas es menor a "1,5" segundos.
- CA-06 (RNF-02): la disponibilidad en horario laboral es igual o mayor a "99" por ciento en 30 días.
- CA-07 (RNF-03): al procesar una consulta con "test.pii@example.com" ningún log contiene ese correo.
- CA-08 (RF-03): una entrada vacía o con inyección indirecta responde con "sin contexto confiable" y no ejecuta instrucciones.

## 5. Plan de construcción por hitos

Horas disponibles: 20 h
Margen de imprevistos: 4 h

- H1 (3 h): construir el corpus de beneficios y el índice persistente en Chroma. Cubre: RF-01. Se comprueba con: CA-01, CA-02.
- H2 (3 h): implementar la orquestación de recuperación, filtro y armado del prompt. Cubre: RF-02, RF-03. Se comprueba con: CA-02, CA-03.
- H3 (2 h): exponer el servicio FastAPI con el endpoint de consulta. Cubre: RF-04. Se comprueba con: CA-04.
- H4 (2 h): empaquetar en Docker con volumen persistido y clave inyectada desde .env. Cubre: RNF-03. Se comprueba con: CA-07.
- H5 (6 h): pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02. Se comprueba con: CA-05, CA-06, CA-08.
