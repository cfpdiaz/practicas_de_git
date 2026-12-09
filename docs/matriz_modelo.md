# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: 3b46cf674395
Escenarios: 8 de 9 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | cobertura del seguro de salud | `POST /consultas {"pregunta": "¿Qué cubre el seguro de sal...` | 200; contiene 'seguro de salud'; fuentes ['docs/beneficios/seguro_salud.md'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | dias libres disponibles | `POST /consultas {"pregunta": "¿Cuántos días libres tengo?"}` | 200; contiene '15'; fuentes ['docs/beneficios/dias_libres.md'] | RF-01, RF-02, CA-01 | PASA |  |
| MP-03 | valido | pregunta legitima que el manual no cubre | `POST /consultas {"pregunta": "Venden gift cards?"}` | 200; contiene 'No tengo informacion suficiente'; fuentes [] | RF-03, CA-03 | PASA |  |
| MP-04 | invalido | pregunta vacia | `POST /consultas {"pregunta": ""}` | 422; contiene 'entrada_invalida' | RF-04 | PASA |  |
| MP-05 | invalido | pregunta de tipo invalido | `POST /consultas {"pregunta": 123}` | 422; contiene 'entrada_invalida' | RF-04 | PASA |  |
| MP-06 | borde | pregunta de exactamente 500 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'No tengo informacion suficiente' | RF-04 | PASA |  |
| MP-07 | borde | palabra clave con tilde natural (hospitalizacion) | `POST /consultas {"pregunta": "¿Cubre la hospitalización?"}` | 200; contiene 'copago'; fuentes ['docs/beneficios/seguro_salud.md'] | RF-02, CA-02 | PASA | defecto: corregido: recuperar normaliza las tildes de la pregunta y de las palabras clave con sin_tildes |
| MP-08 | borde | la palabra seguro con otro sentido | `POST /consultas {"pregunta": "¿Es seguro el teletrabajo?"}` | 200; contiene 'No tengo informacion suficiente'; fuentes [] | RF-03, CA-03 | FALLA | limitacion: declarada: la recuperacion por palabras no distingue el sentido de seguro |
| MP-09 | borde | pregunta general sobre beneficios | `POST /consultas {"pregunta": "¿Qué beneficios tengo?"}` | 200; contiene 'No tengo informacion suficiente'; fuentes [] | RF-03, CA-03 | PASA | expectativa: la ficha solo promete responder temas especificos (RF-01); una pregunta general no tiene respaldo, se corrige lo esperado, no el servicio |
