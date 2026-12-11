# Asistente de Beneficios Internos (RRHH)

Servicio REST en FastAPI e interfaz web mínima para responder consultas de empleados sobre beneficios internos (seguro de salud, días libres, teletrabajo y bonos) citando la fuente documental de cada respuesta.
Los fragmentos de beneficios residen en `servicio/logica.py` (`BENEFICIOS`) y, por omisión, el servicio opera con un modelo simulado sin requerir clave externa; la documentación interactiva vive en `http://127.0.0.1:8000/docs` y la interfaz web en `http://127.0.0.1:8080`.
La referencia completa de la API con ejemplos ejecutados se genera en `docs/api.md` (ver `python generar_api_md.py`).
Operaciones reales de la API (`servicio/main.py`):

- `GET /salud`: devuelve el estado del servicio, `modelo_activo`, `entorno` y si hay clave configurada (`"configurado"` o `"sin clave"`).
- `POST /consultas`: requiere cabecera `Content-Type: application/json` y un cuerpo JSON con el campo `pregunta` (recorta espacios externos; exige entre 3 y 500 caracteres tras el recorte).
- Interfaz web (`interfaz/main.py`): expone `GET /`, `GET /salud` y `GET /preguntar` en el puerto `8080`.

Ejemplo de petición y respuesta en `POST /consultas`:

```json
{"pregunta": "¿Qué cubre el seguro de salud?"}
```

```json
{
  "respuesta": "El seguro de salud cubre consultas médicas, exámenes y hospitalización, con copago según el plan. [fuente: docs/beneficios/seguro_salud.md]",
  "fuentes": ["docs/beneficios/seguro_salud.md"]
}
```

## Beneficios cubiertos por el manual

El asistente conoce cuatro temas de RRHH con sus fuentes documentales:

| Tema | Palabras clave (ejemplos) | Fuente |
|------|---------------------------|--------|
| seguro de salud | seguro, salud, copago, hospitalización, medic, ... | `docs/beneficios/seguro_salud.md` |
| días libres | dias, libres, vacaciones, feriado, descanso, ... | `docs/beneficios/dias_libres.md` |
| teletrabajo | teletrabajo, remoto, home office, distancia | `docs/beneficios/teletrabajo.md` |
| bonos | bono, desempeño, sueldo, incentivo | `docs/beneficios/bonos.md` |

La lista completa y actualizada siempre está en `docs/api.md` (sección **Beneficios cubiertos**).

## Requisitos

- Docker con Compose v2 activo (`docker compose version` y `docker ps` operativos).
- Puertos `8000` (API) y `8080` (interfaz web) disponibles en `127.0.0.1`, según `compose.yaml`.
- Para desarrollo, ejecución local sin Docker y pruebas: `Python 3.11` (versión base de `Dockerfile`) y las dependencias de `requirements-dev.txt`.

## Instalación para desarrollo

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

- **En Windows:** activa el entorno con `.venv\Scripts\activate` (CMD) o `.\.venv\Scripts\Activate.ps1` (PowerShell).
- **Diferencia entre archivos de dependencias:** `requirements.txt` instala únicamente las librerías mínimas del servicio en producción usadas por `Dockerfile` (FastAPI, Uvicorn, Pydantic y `python-dotenv`). Si instalas solo `requirements.txt` e intentas correr las pruebas, faltarán `pytest` y `httpx` (requerido por `TestClient`); `requirements-dev.txt` añade todo el entorno de pruebas, linting (`flake8`) y módulos de soporte.

## Configuración

Copia la plantilla `.env.example` hacia `.env` (el archivo `.env` nunca se sube al repositorio):

```bash
cp .env.example .env
```

En Windows PowerShell puedes usar `Copy-Item .env.example .env`.

Variables declaradas en `.env.example`:

- `GEMINI_API_KEY` (secreto): clave de API para el proveedor externo. Por omisión queda vacía; si falta o está vacía, el servicio arranca igual en modo simulado y `/salud` informa `"modelo": "sin clave"`.
- `ENTORNO` (configuración): ambiente de ejecución (`desarrollo` o `produccion`). Por omisión vale `desarrollo`; si falta, asume `desarrollo`.
- `MODELO` (configuración): modo del respondedor (`"simulado"` o `"real"`). Por omisión vale `"simulado"`; si falta, usa `ModeloSimulado`.
- `PERMITIR_RESPALDO` (configuración): `"1"` permite usar `ModeloRespaldo` cuando se solicita `"real"` y no está disponible. Por omisión vale `"0"`: falla de forma explícita con HTTP `503` (`modelo_no_disponible`).

Variables adicionales de compatibilidad leídas en `servicio/logica.py` (`cargar_configuracion`) y `compose.yaml`:

- `API_KEY` (secreto): clave alternativa leída en `cargar_configuracion()`. Por omisión vacía.
- `API_BASE_URL` (configuración): URL base para cliente externo en `cargar_configuracion()`. Por omisión "https://api.groq.com/openai/v1".
- `API_TIMEOUT` (configuración): tiempo límite en segundos en `cargar_configuracion()`. Por omisión `10.0`.
- `AI_MODEL` (configuración): identificador de modelo externo en `cargar_configuracion()`. Por omisión "openai/gpt-oss-120b".
- `SSL_VERIFY` (configuración): valida certificados TLS en `cargar_configuracion()`. Por omisión `true`.
- `REQUIERE_APROBACION` (configuración): exige aprobación humana en `cargar_configuracion()`. Por omisión `false`.
- `API_URL` (configuración): URL interna que `interfaz/main.py` usa dentro de Docker (`http://api:8000` en `compose.yaml`).

## Cómo arrancar

Con Docker Compose (levanta la API y la interfaz web):

```bash
docker compose up -d --build
```

Direcciones publicadas en local:

- API y documentación OpenAPI: `http://127.0.0.1:8000/docs`
- Interfaz web: `http://127.0.0.1:8080`

Para arrancar solo la API en local sin Docker (mismo punto de entrada que `Dockerfile`):

```bash
python -m uvicorn servicio.main:app --port 8000
```

Si también deseas iniciar la interfaz web sin Docker en otra terminal, ejecuta `python -m uvicorn interfaz.main:app --port 8080`.

> **Nota para Windows PowerShell:** el `curl` nativo (`curl.exe`) no acepta comillas simples en el cuerpo JSON. Usa los ejemplos en Python de una línea que se incluyen en `docs/api.md` junto a cada `curl`, o invoca `curl.exe` con comillas dobles escapadas. Ejemplo:
> ```powershell
> python -c "import httpx; r=httpx.post('http://127.0.0.1:8000/consultas', json={'pregunta': '¿Qué cubre el seguro de salud?'}); print(r.status_code, r.json())"
> ```

## Cómo comprobar que funciona

1. Si arrancaste con Docker, verifica que ambos contenedores reporten estado `healthy` con `docker compose ps`.
2. Consulta el estado de la API en `http://127.0.0.1:8000/salud`. La respuesta esperada en modo local por defecto es:

```json
{"estado": "ok", "modelo_activo": "simulado", "entorno": "desarrollo", "modelo": "sin clave"}
```

   `"modelo_activo": "simulado"` indica que atiende `ModeloSimulado` sobre los beneficios locales; `"modelo": "sin clave"` indica que `GEMINI_API_KEY` no está definida (lo cual es válido en desarrollo).
3. Envía una consulta real de RRHH desde `http://127.0.0.1:8080` o en `http://127.0.0.1:8000/docs` (por ejemplo, `"¿Cuántos días libres tengo?"`) y verifica que responde `"15 hábiles por año"` citando la fuente.
4. Opcionalmente ejecuta el verificador integral del stack Docker:

```bash
python verificar_stack.py
```

## Pruebas

Ejecuta toda la batería automatizada con el entorno virtual activo:

```bash
python -m pytest -q
```

Verificadores complementarios del repositorio:

- `python verificar_matriz.py`: valida los escenarios de `matriz_pruebas.py`.
- `python verificar_mitigaciones.py`: comprueba ataques, alucinaciones y fugas.
- `python verificar_riesgos.py`: verifica la matriz de riesgos y su huella en `docs/matriz_riesgos.md`.
- `python verificar_readme.py`: audita las 8 reglas de este documento.
- `python verificar_parciales.py`: comprueba el plan y las pruebas de `docs/pruebas_parciales.md`.
- `python buscar_secretos.py`: audita que no existan claves expuestas en el árbol ni en `.env.example`.

## Decisiones técnicas

- **Recuperación léxica por palabras clave (`servicio/cadena.py`):** se decidió emparejar la consulta normalizada sin tildes contra las claves de `BENEFICIOS` en `servicio/logica.py`. Se eligió por simplicidad, latencia mínima y cero dependencias de base vectorial en el servicio productivo. Cuesta no resolver sinónimos ni desambiguar palabras polisémicas.
- **Modelo simulado por omisión y política de respaldo (`servicio/respaldo.py`, `servicio/config.py`):** se decidió fijar `MODELO` en simulado y `PERMITIR_RESPALDO` en cero para fallar visiblemente con `503` si falta el cliente real. Permite pruebas deterministas y transparentes vía `/salud` sin depender de cuota ni red externa. Cuesta devolver texto literal de los fragmentos hasta integrar el cliente real.
- **Contratos estrictos con Pydantic y errores uniformes (`servicio/esquemas.py`, `servicio/contratos.py`, `servicio/errores.py`):** se decidió recortar espacios en `pregunta`, validar longitud de 3 a 500 caracteres y devolver `ErrorRespuesta` sin eco del valor recibido. Garantiza validación uniforme y evita reflejar entradas ni trazas internas al cliente. Cuesta rechazar consultas muy cortas y exigir `Content-Type: application/json`.
- **Defensa en capas y registros sin PII (`servicio/seguridad.py`, `servicio/fundamentacion.py`, `servicio/logica.py`):** se decidió filtrar inyecciones en entrada y fragmentos, redactar secretos en salida, bloquear cifras o fuentes inventadas y registrar solo longitud y número de fuentes. Reduce riesgos de inyección, alucinación y fuga de preguntas de empleados en logs. Cuesta mantener reglas explícitas y auditar casos sutiles de forma manual.
- **Arquitectura en dos contenedores (`compose.yaml`, `Dockerfile`, `interfaz/Dockerfile`):** se decidió separar la API (`8000`) de la interfaz web (`8080`) con usuario no root y `HEALTHCHECK` en ambos servicios. Aísla la imagen liviana de producción y coordina el arranque mediante `depends_on` saludable. Cuesta ocupar dos puertos locales y reconstruir imágenes al modificar código.

## Limitaciones conocidas

- **Ambigüedad léxica en `"seguro"` (`MP-08`, `docs/matriz_modelo.md`, riesgo `R-09` en `docs/matriz_riesgos.md`):** preguntar `"¿Es seguro el teletrabajo?"` coincide con la clave `"seguro"` y mezcla la respuesta del seguro de salud con la de teletrabajo, ya que la búsqueda por palabras no distingue el sentido adjetivo del beneficio.
- **Ofuscación de inyecciones con guiones (`A-07`, `ataques.py`, riesgo `R-01` en `docs/matriz_riesgos.md`):** el filtro de entrada busca palabras completas y no detecta órdenes separadas por guiones (por ejemplo `i-g-n-o-r-a`), delegando la protección en el descarte de fragmentos y la limpieza de salida.
- **Afirmaciones agregadas y cifras en letras (`H-04` y `H-05`, `docs/registro_alucinaciones.md`, riesgo `R-06` en `docs/matriz_riesgos.md`):** `servicio/fundamentacion.py` valida dígitos numéricos y documentos citados, pero no detecta afirmaciones inventadas sin dígitos (`H-04`) ni cifras escritas con letras como `"veinte"` (`H-05`); se mitiga con revisión manual de 20 respuestas semanales.
- **Preguntas generales sobre beneficios (`MP-09`, `docs/matriz_modelo.md`):** consultas amplias sin términos específicos (como `"¿Qué beneficios tengo?"`) devuelven la respuesta segura de falta de información verificada.

## Estructura del repositorio

- `servicio/`: paquete de la API FastAPI (`servicio/main.py`, `servicio/config.py`, `servicio/esquemas.py`, `servicio/logica.py`, `servicio/cadena.py`, `servicio/respaldo.py`, `servicio/seguridad.py`, `servicio/fundamentacion.py`, `servicio/contratos.py`, `servicio/errores.py`).
- `interfaz/`: frontal web en FastAPI (`interfaz/main.py`, `interfaz/Dockerfile`, `interfaz/requirements.txt`).
- `tests/`: batería de pruebas de integración y parciales (`tests/test_api.py`, `tests/test_auditoria_regresion.py`, `tests/parciales/`).
- `docs/`: artefactos de diseño, pruebas, riesgos y fricción (`docs/ficha_diseno_funcional.md`, `docs/matriz_modelo.md`, `docs/matriz_pruebas.md`, `docs/matriz_riesgos.md`, `docs/registro_alucinaciones.md`, `docs/pruebas_parciales.md`, `docs/verificacion_cruzada.md`, `docs/diario_de_friccion.md`, `docs/api.md`, `docs/prueba_transferencia.md`).
- Archivos raíz de despliegue y dependencias: `Dockerfile`, `compose.yaml`, `requirements.txt`, `requirements-dev.txt`, `.env.example`.
- Verificadores y herramientas en raíz: `verificar_stack.py`, `verificar_matriz.py`, `verificar_mitigaciones.py`, `verificar_riesgos.py`, `verificar_parciales.py`, `verificar_entrega.py`, `verificar_readme.py`, `buscar_secretos.py`, `contar_friccion.py`, `mirar.py`.
- Paquetes auxiliares del repositorio: `core/`, `prompts/`, `rag/`.

## Cómo detener

- Si ejecutaste con Docker Compose:

```bash
docker compose down
```

- Si levantaste `uvicorn` en consola local: presiona `Ctrl+C` en la terminal correspondiente.

## Problemas frecuentes

- **Puerto `8000` u `8080` ocupado (`Errno 98` en Linux o macOS, `Errno 10048` en Windows):** ya existe un servidor escuchando en ese puerto; detén la instancia previa (`docker compose down` o cierra el proceso `uvicorn` anterior) o inicia la API en otro puerto con `--port 8001` (o ajusta `ports` en `compose.yaml`).
- **Error `502` `"No se pudo contactar a la API"` en la interfaz (`8080`):** el servicio `api` está detenido; levántalo con `docker compose up -d api` o inicia `servicio.main:app` en el puerto `8000`.
- **`GET /salud` devuelve `"modelo": "sin clave"` y `"modelo_activo": "simulado"`:** `GEMINI_API_KEY` está vacía o `MODELO` sigue en `"simulado"`; el comportamiento es normal para desarrollo sin clave.
- **`No module named pytest` o falta `httpx` al ejecutar pruebas:** se instaló `requirements.txt` en lugar de `requirements-dev.txt`; ejecuta `pip install -r requirements-dev.txt`.
- **`GET /` devuelve `404` en el puerto `8000`:** la API no expone ruta raíz; utiliza `/docs` o `/salud` en `127.0.0.1:8000` y `/` en `127.0.0.1:8080`.