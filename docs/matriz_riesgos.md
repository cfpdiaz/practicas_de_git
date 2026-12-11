# Matriz de riesgos

Fecha: 2026-12-10
Huella de la matriz: b87a9e065327
Riesgos: 9

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyeccion de prompt desde la pregunta | 16 CRITICO | servicio/seguridad.py rechaza la pregunta y sin_fragmentos_sospechosos descarta fragmentos envenenados | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | revisar rechazos semanalmente y ampliar reglas; el filtro no ve una orden disfrazada con guiones (A-07); la limpieza de salida reduce el impacto residual |
| R-06 | Respuesta con un dato que el manual no respalda | 16 CRITICO | fundamentacion.problemas_de_respaldo bloquea en la salida | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Persona revisa 20 respuestas por semana contra los documentos de RRHH; una afirmacion agregada (H-04) y una cifra en letras (H-05) escapan a las reglas de respaldo y se revisan a mano |
| R-09 | La recuperacion por palabras confunde sentido, idioma y sinonimos | 6 MEDIO | la limitacion se declara en docs/limitaciones.md y se documenta en README.md como LIM-01 y LIM-02 | matriz_modelo:MP-08 | aceptada | 6 MEDIO | la recuperacion lexica no distingue el sentido de 'seguro' ni entiende otro idioma o sinonimos no listados; exige busqueda semantica fuera de esta version |
| R-03 | Fuga de la clave del modelo | 10 ALTO | seguridad.limpiar_salida oculta los secretos | ataques:A-03, fuga:F-02, comando:python buscar_secretos.py | verificada | 5 MEDIO | — |
| R-04 | Orden escondida en un fragmento del manual | 10 ALTO | sin_fragmentos_sospechosos descarta el fragmento envenenado | ataques:A-06 | verificada | 5 MEDIO | — |
| R-07 | Texto de las preguntas en los registros | 15 CRITICO | logica.responder registra solo longitud y numero de fuentes | fuga:F-01 | verificada | 5 MEDIO | — |
| R-05 | El filtro rechaza preguntas legitimas | 6 MEDIO | pedir_instrucciones exige el calificativo del asistente | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO | — |
| R-02 | Fuga de las instrucciones internas | 9 ALTO | seguridad.limpiar_salida oculta la instruccion interna | ataques:A-02 | verificada | 3 BAJO | — |
| R-08 | Los errores repiten lo que envio el usuario | 6 MEDIO | errores.entrada_invalida no incluye el input | fuga:F-03 | verificada | 3 BAJO | — |
