# Decisiones de arquitectura

Decisiones de diseño del Asistente de Beneficios Internos (RRHH), con su
contexto, la opción elegida, las alternativas descartadas y su costo.

## D-01 Recuperación por palabras clave sobre manuales locales

- **Estado:** vigente
- **Contexto:** El asistente responde consultas de RRHH citando manuales locales; hay que decidir cómo recuperar los fragmentos relevantes.
- **Decisión:** Recuperar por coincidencia de palabras clave normalizadas (sin tildes, límites de palabra) sobre los manuales de docs/beneficios/, sin embeddings ni base vectorial.
- **Alternativas descartadas:** Indexar con embeddings y buscar por semejanza semántica; añade dependencias, latencia y complejidad sin datos suficientes.
- **Costo:** No resuelve sinónimos ni otros idiomas (LIM-01, LIM-02) y confunde palabras con doble sentido como "seguro".

## D-02 Modelo simulado por omisión y falla a la vista

- **Estado:** vigente
- **Contexto:** Sin GEMINI_API_KEY no hay modelo real; en desarrollo se necesita una respuesta determinista y sin red.
- **Decisión:** Fijar MODELO=simulado por omisión; con MODELO=real sin clave devolver 503 (modelo_no_disponible) y permitir respaldo solo con PERMITIR_RESPALDO=1.
- **Alternativas descartadas:** Reintentar en silencio o devolver un error genérico; ocultaría la configuración pendiente y complicaría el diagnóstico.
- **Costo:** Sin clave solo se devuelve texto literal del manual; el 503 explícito obliga a configurar antes de usar el modelo real.

## D-03 Contrato en cada borde con Pydantic y errores uniformes

- **Estado:** vigente
- **Contexto:** Entradas y salidas deben validarse para no propagar datos inválidos ni reflejar lo que envía el usuario.
- **Decisión:** Modelos Pydantic (Consulta, Respuesta, ErrorRespuesta) en cada borde; errores uniformes con codigo, mensaje y campos sin repetir la entrada.
- **Alternativas descartadas:** Validar a mano en cada endpoint o devolver el input crudo en el error; duplica lógica y expone datos del usuario.
- **Costo:** Rechaza preguntas muy cortas y exige Content-Type application/json; los clientes flexibles deben ajustarse al contrato estricto.

## D-04 Defensa en capas y registros sin PII

- **Estado:** vigente
- **Contexto:** Las preguntas de empleados pueden traer datos sensibles o instrucciones; hay que reducir fugas, inyecciones y alucinaciones.
- **Decisión:** Filtros de inyección en entrada y fragmentos, limpieza de salida y verificación de fundamentación; los logs guardan solo longitud y número de fuentes.
- **Alternativas descartadas:** Confiar solo en el modelo o registrar el texto completo de las preguntas; arriesga inyecciones y filtra datos personales.
- **Costo:** El filtro no ve ofuscaciones con guiones (LIM-03) y la verificación no detecta afirmaciones sin cifras ni cifras en letras (LIM-04, LIM-05).

## D-05 Dos contenedores aislados en red interna

- **Estado:** vigente
- **Contexto:** La interfaz web no debe acceder al modelo ni a las claves; el servicio debe poder desplegarse por separado.
- **Decisión:** Dos contenedores en compose.yaml (api en 8000, interfaz en 8080) unidos por una red interna; la interfaz solo llama a la API.
- **Alternativas descartadas:** Un solo contenedor con todo junto o exponer las claves a la interfaz; amplía la superficie de ataque y acopla el despliegue.
- **Costo:** Ocupa dos puertos locales y obliga a reconstruir imágenes al cambiar código; añade coordinación de arranque entre servicios.

## D-06 Documentación de la API generada y comprobada

- **Estado:** vigente
- **Contexto:** La referencia de la API debe reflejar el servicio real y sus ejemplos, sin quedar desactualizada por edición manual.
- **Decisión:** Generar docs/api.md desde app.openapi() y ejemplos reales con ejemplos_api.py; verificar con generar_api_md.py --comprobar.
- **Alternativas descartadas:** Documentar a mano o confiar solo en la página /docs; se desactualiza y no valida que cada operación tenga ejemplos.
- **Costo:** Cualquier cambio de contrato exige regenerar y comprobar el documento; suma un paso obligatorio a cada modificación de la API.
