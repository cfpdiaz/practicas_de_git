# Referencia de la API

> Documento generado automaticamente. No editar a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Verifica que el servicio responde

Estado de salud, entorno y estado de configuración del modelo.

### Campos de la respuesta

| Campo | Significado |
|-------|-------------|
| estado | Estado general del servicio ('ok' o 'error'). |
| modelo_activo | Nombre del modelo que está atendiendo ('simulado', 'respaldo', 'real' o 'ninguno'). |
| entorno | Entorno de ejecución ('desarrollo' o 'produccion'). |
| modelo | Estado de la clave del modelo real ('configurado' o 'sin clave'). |
| motivo | Solo presente si estado='error': razón por la que el modelo real no está disponible. |

### Respuestas

| Codigo | Descripcion |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | El modelo no esta disponible. |

### Ejemplos

#### E-01. Servicio listo

```bash
curl -s http://127.0.0.1:8000/salud
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx; r=httpx.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "modelo_activo": "simulado",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

#### E-08. GET /salud con MODELO=real sin GEMINI_API_KEY

*Condicion: MODELO=real, sin `GEMINI_API_KEY`.*

```bash
curl -s http://127.0.0.1:8000/salud
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx; r=httpx.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "estado": "error",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

## POST /consultas

Responde una consulta de beneficios internos

Resuelve la pregunta de beneficios y devuelve la respuesta con sus fuentes.

### Cuerpo de peticion (JSON)

| Campo | Tipo | Requerido | Restriccion | Descripcion |
|-------|------|-----------|-------------|-------------|
| pregunta | string | Si | 3 a 500 caracteres | Pregunta en lenguaje natural sobre beneficios internos (de 3 a 500 caracteres). |

### Beneficios cubiertos

| Tema | Palabras clave (ejemplos) | Fuente |
|------|---------------------------|--------|
| seguro de salud | seguro, salud, copago, hospitalización, medic, ... | docs/beneficios/seguro_salud.md |
| días libres | dias, libres, vacaciones, feriado, feriados, ... | docs/beneficios/dias_libres.md |
| teletrabajo | teletrabajo, remoto, remota, home office, distancia | docs/beneficios/teletrabajo.md |
| bonos | bono, bonos, desempeno, sueldo, sueldos, ... | docs/beneficios/bonos.md |

### Respuestas

| Codigo | Descripcion |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada invalida. |
| 503 | El modelo no esta disponible. |

### Ejemplos

#### E-02. Consulta con respaldo en el manual (seguro de salud)

```bash
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Qué cubre el seguro de salud?"}'
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx, json; r=httpx.post('http://127.0.0.1:8000/consultas', json={"pregunta": "¿Qué cubre el seguro de salud?"}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "El seguro de salud cubre consultas médicas, exámenes y hospitalización, con copago según el plan. [fuente: docs/beneficios/seguro_salud.md]",
  "fuentes": [
    "docs/beneficios/seguro_salud.md"
  ]
}
```

#### E-03. Consulta legítima fuera del manual (plan dental)

```bash
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cubre el plan dental?"}'
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx, json; r=httpx.post('http://127.0.0.1:8000/consultas', json={"pregunta": "¿Cubre el plan dental?"}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "No tengo informacion suficiente y verificada para responder esto.",
  "fuentes": []
}
```

#### E-04. Campo faltante (pregunta ausente)

```bash
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"question": "seguro de salud"}'
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx, json; r=httpx.post('http://127.0.0.1:8000/consultas', json={"question": "seguro de salud"}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La entrada no es válida.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

#### E-05. Pregunta demasiado corta (menos de 3 caracteres)

```bash
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "hi"}'
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx, json; r=httpx.post('http://127.0.0.1:8000/consultas', json={"pregunta": "hi"}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La entrada no es válida.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at least 3 characters"
    }
  ]
}
```

#### E-06. Pregunta solo espacios (min_length falla tras strip)

```bash
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "   "}'
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx, json; r=httpx.post('http://127.0.0.1:8000/consultas', json={"pregunta": "   "}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La entrada no es válida.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at least 3 characters"
    }
  ]
}
```

#### E-07. Pregunta demasiado larga (más de 500 caracteres)

```bash
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}'
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx, json; r=httpx.post('http://127.0.0.1:8000/consultas', json={"pregunta": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La entrada no es válida.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at most 500 characters"
    }
  ]
}
```

#### E-09. POST /consultas con MODELO=real sin GEMINI_API_KEY

*Condicion: MODELO=real, sin `GEMINI_API_KEY`.*

```bash
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Qué cubre el seguro de salud?"}'
```

*En Windows PowerShell, o si prefieres Python:*

```bash
python -c "import httpx, json; r=httpx.post('http://127.0.0.1:8000/consultas', json={"pregunta": "¿Qué cubre el seguro de salud?"}); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY."
}
```

## Formato de los errores

Todos los errores devuelven un objeto JSON con la estructura `ErrorRespuesta`:

```json
{
  "properties": {
    "codigo": {
      "type": "string",
      "title": "Codigo",
      "description": "Código estable del error."
    },
    "mensaje": {
      "type": "string",
      "title": "Mensaje",
      "description": "Mensaje legible del error."
    },
    "campos": {
      "anyOf": [
        {
          "items": {
            "$ref": "#/components/schemas/CampoInvalido"
          },
          "type": "array"
        },
        {
          "type": "null"
        }
      ],
      "title": "Campos",
      "description": "Campos inválidos, cuando aplica (por ejemplo, entrada inválida)."
    }
  },
  "type": "object",
  "required": [
    "codigo",
    "mensaje"
  ],
  "title": "ErrorRespuesta",
  "description": "Estructura unificada de error devuelta por la API."
}
```

El campo `campos` (opcional) es un array de objetos `CampoInvalido`:

```json
{
  "properties": {
    "campo": {
      "type": "string",
      "title": "Campo",
      "description": "Nombre del campo con error de validación."
    },
    "problema": {
      "type": "string",
      "title": "Problema",
      "description": "Descripción del problema detectado en el campo."
    }
  },
  "type": "object",
  "required": [
    "campo",
    "problema"
  ],
  "title": "CampoInvalido",
  "description": "Detalle de un campo con error de validación."
}
```

**Codigos de error estables:**

| Codigo HTTP | Codigo estable | Cuando ocurre |
|-------------|----------------|---------------|
| 422 | `entrada_invalida` | Validacion de entrada fallida (campo faltante, longitud, formato) |
| 404 | `no_encontrado` | Recurso no encontrado |
| 405 | `metodo_no_permitido` | Metodo HTTP no permitido en la ruta |
| 500 | `error_interno` | Error inesperado del servidor |
| 503 | `modelo_no_disponible` | Modelo real no disponible y sin respaldo |
