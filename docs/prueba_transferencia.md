# Prueba cruzada de transferencia

Fecha: 2026-12-10
Huella: bce76a8a6583
Lector: companero de curso (Windows 11)
Meta: <= 30 min, 0 preguntas al autor
Pasadas: 2

## Pasadas

| Nº | Minutos | Preguntas | Llegó a respuesta | Cumple meta |
|----|---------|-----------|-------------------|-------------|
| 1 | 34 | 2 | Si | No |
| 2 | 19 | 0 | Si | Si |

## Observaciones

| ID | Pasada | Preguntó | Causa | Estado | Descripción | Arreglo / Ref | Verificación |
|----|--------|----------|-------|--------|-------------|---------------|--------------|
| T-01 | 1 | Si | documentacion | resuelta | Consulto por un tema no cubierto (ej. estacionamiento o bono anual) y no sabia q... | Tabla de beneficios cubiertos en docs/api.md y mencion en README.md. | docs/api.md: Beneficios cubiertos |
| T-02 | 1 | No | documentacion | resuelta | No entendio la diferencia entre 'modelo' y 'modelo_activo' en /salud. | Tabla con el significado de los campos de /salud. | docs/api.md: Campos de la respuesta |
| T-03 | 1 | No | entorno | resuelta | En Windows PowerShell, curl no acepto el cuerpo JSON entre comillas simples. | Ejemplo en Python de una linea junto a cada curl y nota en README.md. | docs/api.md: En Windows PowerShell |
| T-04 | 1 | Si | documentacion | resuelta | Arranco con MODELO=real sin GEMINI_API_KEY, recibio 503 y ese estado no figuraba... | Declarar 503 en /salud y /consultas con los ejemplos E-08 y E-09. | docs/api.md: E-08 |
| T-05 | 1 | No | producto | declarada | Pregunto en ingles (ej. 'health insurance' o 'vacation policy') y el servicio no... | LIM-02 | — |
| T-06 | 1 | No | producto | declarada | Pregunto en espanol con un sinonimo real que el recuperador no reconoce (verific... | LIM-02 | — |

## Resumen por causa

- documentacion: 3
- entorno: 1
- producto: 2

## Resumen por estado

- resuelta: 4
- declarada: 2

## Meta final

Meta cumplida: Sí
