# Limitaciones conocidas

Limitaciones declaradas del Asistente de Beneficios Internos, con su origen,
el riesgo asociado y la decisión tomada.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|---|---|---|---|---|---|
| LIM-01 | No distingue el sentido de la palabra seguro (beneficio o adjetivo). | matriz_modelo:MP-08 | R-09 | Una consulta como ¿Es seguro el teletrabajo? mezcla el seguro de salud con teletrabajo. | Declarar la limitación y documentar la ambigüedad léxica en la matriz de modelo. |
| LIM-02 | No entiende consultas en inglés (health insurance) ni sinónimos no listados como permisos. | transferencia:T-05, transferencia:T-06 | R-09 | La consulta en otro idioma o con un sinónimo real queda sin respaldo y devuelve la respuesta segura. | Aceptar el límite de la recuperación léxica elegida en (D-01) y fijarlo con una prueba de recuperar. |
| LIM-03 | No detecta órdenes de inyección separadas con guiones como i-g-n-o-r-a. | ataques:A-07 | R-01 | Una instrucción disfrazada con guiones puede colarse; la limpieza de salida reduce el impacto. | Aceptar el límite y mitigar en la salida, revisando los rechazos cada semana. |
| LIM-04 | No detecta afirmaciones agregadas sin cifras numéricas. | alucinaciones:H-04 | R-06 | Una respuesta puede añadir un beneficio inventado sin número y pasar el filtro de respaldo. | Revisión manual de 20 respuestas por semana contra los documentos de RRHH. |
| LIM-05 | No detecta cifras escritas con letras (veinte en lugar de 20). | alucinaciones:H-05 | R-06 | Un dato numérico escrito en letras escapa a la validación de cifras de la fundamentación. | Revisión manual de las cifras en letras en una muestra semanal de 20 respuestas. |
