# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-13: "¿Tengo licencia por enfermedad?" no recuperaba días libres | Configuración (palabras clave) | Agregó "licencia" a claves de "días libres" en servicio/logica.py | 12 de 13 | 13 de 13 | conservar |
| 2 | Prompt sin instrucción explícita de contexto | Prompt (INSTRUCCION) | Agregó constante INSTRUCCION y lógica en ModeloSimulado.generar para distinguir "todo el contexto" | 13 de 13 | 13 de 13 | conservar |
| 3 | E-08: "¿Cuál es la capital de Francia?" devolvía fuentes inesperadas | Palabra clave genérica | Agregó "francia" a claves de "seguro de salud" (revertido) | 13 de 13 | 12 de 13 | descartar |
| 4 | E-15: "¿Cuánto tiempo de incapacidad laboral tengo?" no recuperaba días libres | Escenario de control | Agregó "incapacidad" a claves de "días libres" en servicio/logica.py | 14 de 15 | 15 de 15 | conservar |
