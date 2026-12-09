<!-- AUTO:INICIO -->
Ejecutado: 2026-12-09 21:51:17 UTC

## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-09 21:51:17 |
| Commit del código | 5436ab2 (con cambios sin confirmar) |
| Python | 3.12.5 |
| Imágenes | api: asistente-soporte/api:0.4, running; interfaz: asistente-soporte/interfaz:0.1, running |
| Modelo | respaldo |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Contenedor interfaz | real | Servidor web FastAPI en puerto 8080 que reenvía a la API. |
| Contenedor API | real | Servidor FastAPI en puerto 8000 que ejecuta lógica de negocio. |
| Recuperación en memoria | simulado | Función recuperar() con coincidencia léxica sobre BENEFICIOS. |
| ModeloSimulado | simulado | Modelo de lenguaje simulado que genera respuestas a partir del contexto. |
| ModeloRespaldo | respaldo | Modelo de respaldo (simulado) que se usa cuando el modelo real no está disponible. |
| ModeloReal | real | Cliente Gemini real (requiere GEMINI_API_KEY y cliente integrado). |
| Datos y reglas de RRHH | simulado | BENEFICIOS y PATRONES_INYECCION definidos en servicio/logica.py. |

## Resultados

- Escenarios: 15 de 15 cumplidos (por la interfaz).
- Pruebas automáticas: 258 pasan, 0 fallan.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | variante | pasa |
| E-14 | control | pasa |
| E-15 | control | pasa |

---

<!-- AUTO:FIN -->
## Qué se observó

Se ejecutaron 15 escenarios E2E contra la interfaz (puerto 8080) y todos pasaron (15 de 15). Los escenarios cubren: consultas frecuentes de seguro de salud y teletrabajo (E-01, E-02), variantes de entrada con mayúsculas, tildes, sinónimos y espacios sobrantes (E-03 a E-06), una consulta compuesta sobre días libres y teletrabajo (E-07), consultas fuera de alcance que devuelven "No tengo información suficiente" con fuentes vacías (E-08, E-09), control de no-mezcla para asegurar que una consulta de seguro no arrastra datos de teletrabajo (E-10), y validaciones 422 para preguntas vacías y excedentes de 500 caracteres (E-11, E-12). Los escenarios E-13 a E-15 son de control para validar sinónimos de días libres ("licencia", "incapacidad laboral") y una palabra clave existente ("distancia"). El modelo activo durante la ejecución fue **ModeloRespaldo** (modo `respaldo`), ya que `MODELO=real` pero `GEMINI_API_KEY` no está configurada y `PERMITIR_RESPALDO=1`.

## Qué no se probó

No se probó el **modelo real de Gemini** (falta `GEMINI_API_KEY`, se usa `ModeloRespaldo` en su lugar). No se probó la concurrencia de múltiples usuarios simultáneos. No se probó la persistencia de datos ni la base de datos. No se probó el endpoint `/consultas` directamente (solo a través de la interfaz `/preguntar`). No se probó el comportamiento con red caída o latencia elevada.

## Siguiente paso

Integrar el modelo de lenguaje real configurando `GEMINI_API_KEY` y validar que las respuestas sean generadas por el LLM en lugar del `ModeloRespaldo`, manteniendo todos los 15 escenarios E2E en verde.
