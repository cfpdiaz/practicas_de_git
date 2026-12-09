# Componentes de Respaldo - Políticas y Contratos

## Resumen

Este documento describe la arquitectura de respaldo para el Asistente de Beneficios Internos cuando el modelo real (Gemini u otro proveedor) no está disponible.

## Componentes

| Componente | Clase | Modo | Descripción |
|------------|-------|------|-------------|
| Modelo Real | `ModeloReal` | `real` | Cliente Gemini real (requiere GEMINI_API_KEY y cliente integrado) |
| Modelo Simulado | `ModeloSimulado` | `simulado` | Respuestas basadas en reglas sobre BENEFICIOS |
| Modelo Respaldo | `ModeloRespaldo` | `respaldo` | Alias de ModeloSimulado usado como fallback |

## Reglas de Selección (5 reglas)

| Prioridad | Condición | Modelo Seleccionado |
|-----------|-----------|---------------------|
| 1 | `modelo_pedido() != "real"` | `ModeloSimulado` |
| 2 | `modelo_pedido() == "real"` Y modelo real disponible | `ModeloReal` |
| 3 | `modelo_pedido() == "real"` NO disponible + `respaldo_permitido() == True` | `ModeloRespaldo` |
| 4 | `modelo_pedido() == "real"` NO disponible + respaldo NO permitido | `ModeloNoDisponible` (503) |

## Disponibilidad del Modelo Real

El modelo real se considera disponible **solo si se cumplen ambas condiciones**:

1. `config.modelo_configurado()` == `True` (existe `GEMINI_API_KEY` válida)
2. `respaldo.CLIENTE_INTEGRADO` == `True` (cliente Gemini integrado)

Si falta la API key → motivo: `"falta GEMINI_API_KEY"`
Si falta cliente integrado → motivo: `"el cliente de Gemini aun no esta integrado"`

## Configuración

Variables de entorno en `.env` / `.env.example`:

```env
# Modelo que atiende: "simulado" (por omisión) o "real"
MODELO=simulado

# 1 permite que un respaldo reemplace al modelo real si este no está disponible
# Por omisión, 0: falla a la vista (503)
PERMITIR_RESPALDO=0
```

En `compose.yaml` (servicio `api`):
```yaml
environment:
  MODELO: ${MODELO:-simulado}
  PERMITIR_RESPALDO: ${PERMITIR_RESPALDO:-0}
```

## Excepciones

| Excepción | Código HTTP | Cuándo se lanza |
|-----------|-------------|-----------------|
| `ModeloNoDisponible` | 503 | Modelo real no disponible y `PERMITIR_RESPALDO=0` |

## Endpoint `/salud` - Respuestas

### Modelo real disponible (`MODELO=real`, GEMINI_API_KEY presente)
```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "configurado",
  "modelo_activo": "real"
}
```

### Respaldo permitido (`MODELO=real`, sin API key, PERMITIR_RESPALDO=1)
```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "respaldo"
}
```

### Sin respaldo permitido (`MODELO=real`, sin API key, `PERMITIR_RESPALDO=0`)
```json
HTTP 503
{
  "estado": "error",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

### Modelo simulado por defecto (`MODELO=simulado`)
```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "simulado"
}
```

## Contratos de Prueba

Archivo: `tests/parciales/test_respaldo.py`

Pruebas de contrato:
- `test_contrato_modelo_simulado`: `ModeloSimulado.nombre == "simulado"`
- `test_contrato_modelo_respaldo`: `ModeloRespaldo.nombre == "respaldo"`
- `test_contrato_modelo_real`: `ModeloReal.nombre == "real"`
- `test_elegir_modelo_simulado`: `elegir_modelo()` devuelve `ModeloSimulado` cuando `MODELO=simulado`
- `test_elegir_modelo_real`: `elegir_modelo()` devuelve `ModeloReal` cuando `MODELO=real` y hay API key
- `test_elegir_modelo_respaldo`: `elegir_modelo()` devuelve `ModeloRespaldo` cuando `MODELO=real`, sin API key, `PERMITIR_RESPALDO=1`
- `test_elegir_modelo_error_503`: `elegir_modelo()` lanza `ModeloNoDisponible` cuando `MODELO=real`, sin API key, `PERMITIR_RESPALDO=0`

## Endpoint `/salud` en pruebas E2E

En `escenarios.py` agregar:
- E-16: `/salud` con `MODELO=real`, sin API key, `PERMITIR_RESPALDO=1` → `modelo_activo: "respaldo"`
- E-17: `/salud` con `MODELO=real`, sin API key, `PERMITIR_RESPALDO=0` → HTTP 503, `modelo_activo: "ninguno"`