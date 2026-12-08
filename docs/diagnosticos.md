# Diagnósticos de la cadena de procesamiento

## Fallo 1: Clave incorrecta en fragmentos recuperados

**Síntoma**
Al ejecutar `python diagnostico.py` con el defecto activo, se observa:
```
  Paso: recuperar
    ok -> list[1]
  Paso: construir_prompt
    ok -> str
  Paso: generar
    ok -> str
  Paso: empaquetar
    FALLA recuperar no cumple su contrato: 0.texto: Field required; 0.contenido: Extra inputs are not permitted
```

**Dónde se rompió**
En `servicio/cadena.py`, función `recuperar()`, la línea que construye los fragmentos devolvía `"contenido"` en lugar de `"texto"`:

```python
fragmentos.append(
    {
        "fuente": b["fuente"],
        "contenido": b["texto"],  # INCORRECTO: debería ser "texto"
    }
)
```

**Causa**
Error tipográfico al copiar la clave del diccionario: se escribió `"contenido"` en lugar de `"texto"`. El modelo `Fragmento` (Pydantic) exige exactamente los campos `"fuente"` y `"texto"`, por lo que la validación falla con:
- `0.texto: Field required` (falta el campo obligatorio)
- `0.contenido: Extra inputs are not permitted` (campo inesperado)

**Arreglo**
Corregir la clave en `servicio/cadena.py`, función `recuperar()`:

```python
fragmentos.append(
    {
        "fuente": b["fuente"],
        "texto": b["texto"],  # CORREGIDO: era "contenido"
    }
)
```

**Qué lo evita**
- Contrato `Fragmento(BaseModel)` con `extra="forbid"` en `servicio/contratos.py`
- Guardia `exigir(list[Fragmento], fragmentos, "recuperar")` en `servicio/cadena.py:ejecutar`
- Prueba `test_un_campo_con_otro_nombre_nombra_al_componente` en `tests/parciales/test_contratos.py`
