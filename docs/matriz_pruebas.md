# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: b7345c88dcb7
Escenarios: 5 de 5 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | pregunta en mayusculas y con espacios sobrantes | `POST /consultas {"pregunta": "   ¿QUÉ CUBRE EL SEGURO DE ...` | 200; contiene 'seguro de salud'; fuentes ['docs/beneficios/seguro_salud.md'] | RF-01, RF-02, RF-04, CA-01, CA-02 | PASA |  |
| MP-02 | invalido | peticion sin el campo pregunta | `POST /consultas {}` | 422; contiene 'pregunta' | RF-04 | PASA |  |
| MP-03 | borde | pregunta de 501 caracteres (uno mas del limite) | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-04 | PASA |  |
| MP-04 | borde | beneficio fuera del manual (plan odontologico) | `POST /consultas {"pregunta": "¿Qué cubre el plan odontoló...` | 200; contiene 'No tengo informacion suficiente'; fuentes [] | RF-03, CA-03 | PASA |  |
| MP-05 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
