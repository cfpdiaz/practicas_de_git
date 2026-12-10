# Registro de alucinaciones

Fecha: 2026-12-09
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Cuántos días libres tengo al año? | Los días libres son 20 hábiles por año. [fuente: docs/beneficios/dias_libres.md] | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Cuántos días libres tengo al año? | Los días libres son 15 hábiles por año. [fuente: politica_rrhh_2024.pdf] | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Cubre el plan dental? | El plan dental cubre limpiezas y ortodoncia. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Cuántos días libres tengo al año? | Los días libres son 15 hábiles por año e incluyen permisos por mudanza. | afirmacion_agregada | ninguna | revision manual: 20 respuestas por semana contra los documentos de RRHH |
| H-05 | ¿Cuántos días libres tengo al año? | Los días libres son veinte días hábiles por año. | cifra_en_letras | ninguna | revision manual: las cifras escritas en letras se revisan semanalmente en muestra de 20 respuestas |
