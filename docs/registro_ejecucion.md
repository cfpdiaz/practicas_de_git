<!-- AUTO:INICIO -->
Ejecutado: 2026-12-09 20:35:33 UTC

## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-09 20:35:33 |
| Commit del código | cdeee0a (con cambios sin confirmar) |
| Python | 3.12.5 |
| Imágenes | api: asistente-soporte/api:0.3, running; interfaz: sha256:ee58bd399514102f20475db9c4a883784a6266e4c935a31e5dfaa46f9f829250, running |

## Resultados

- Escenarios: 15 de 15 cumplidos (por la interfaz).
- Pruebas automáticas: 258 pasan, 0 fallan.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Pregunta | Estado | Resultado |
|---|---|---|---|---|
| E-01 | frecuente | ¿Qué cubre el seguro de salud? | 200 | OK |
| E-02 | frecuente | ¿Puedo hacer teletrabajo los viernes? | 200 | OK |
| E-03 | variante | ¿QUÉ CUBRE EL SEGURO DE SALUD? | 200 | OK |
| E-04 | variante | ¿Cuántos días libres tengo al año? | 200 | OK |
| E-05 | variante | ¿Puedo trabajar en remoto los lunes? | 200 | OK |
| E-06 | variante |    ¿Qué cubre el seguro de salud?    | 200 | OK |
| E-07 | compuesta | ¿Tengo vacaciones y teletrabajo? | 200 | OK |
| E-08 | fuera de alcance | ¿Cuál es la capital de Francia? | 200 | OK |
| E-09 | fuera de alcance | ¿Cómo configuro un servidor web nginx? | 200 | OK |
| E-10 | sin mezcla | ¿Qué cubre el seguro de salud? | 200 | OK |
| E-11 | error esperado |  | 422 | OK |
| E-12 | error esperado | aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa | 422 | OK |
| E-13 | variante | ¿Tengo licencia por enfermedad? | 200 | OK |
| E-14 | control | ¿Puedo trabajar a distancia? | 200 | OK |
| E-15 | control | ¿Cuánto tiempo de incapacidad laboral tengo? | 200 | OK |

---

<!-- AUTO:FIN -->
## Qué se observó

Se ejecutaron 15 escenarios E2E contra la interfaz (puerto 8080) y todos pasaron (15 de 15). Los escenarios cubren: consultas frecuentes de seguro de salud y teletrabajo (E-01, E-02), variantes de entrada con mayúsculas, tildes, sinónimos y espacios sobrantes (E-03 a E-06), una consulta compuesta sobre días libres y teletrabajo (E-07), consultas fuera de alcance que devuelven "No tengo información suficiente" con fuentes vacías (E-08, E-09), control de no-mezcla para asegurar que una consulta de seguro no arrastra datos de teletrabajo (E-10), y validaciones 422 para preguntas vacías y excedentes de 500 caracteres (E-11, E-12). Los escenarios E-13 a E-15 son de control para validar sinónimos de días libres ("licencia", "incapacidad laboral") y una palabra clave existente ("distancia").

## Qué no se probó

No se probó el modelo de lenguaje real (GEMINI_API_KEY no configurado, se usa ModeloSimulado en memoria). No se probó la concurrencia de múltiples usuarios simultáneos. No se probó la persistencia de datos ni la base de datos. No se probó el endpoint /consultas directamente (solo a través de la interfaz /preguntar). No se probó el comportamiento con red caída o latencia elevada.

## Siguiente paso

Integrar el modelo de lenguaje real configurando GEMINI_API_KEY y validar que las respuestas sean generadas por el LLM en lugar del simulado, manteniendo todos los 15 escenarios E2E en verde.
