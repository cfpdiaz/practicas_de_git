# Plan de pruebas parciales

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|------------|---------|--------|-------|---------|---------------------|-----------|
| recuperar | pregunta: str | list[dict[str, str]] | ModeloEspia | servicio/cadena.py | D1: recuperar devuelve [] | sí |
| recuperar | pregunta: str | list[dict[str, str]] | ModeloEspia | servicio/cadena.py | D5: contenido en lugar de texto | sí |
| construir_prompt | pregunta: str, fragmentos: list[dict] | str | ModeloEspia | servicio/cadena.py | D2: contexto vacío | sí |
| ModeloSimulado.generar | prompt: str | str | ModeloEspia | servicio/cadena.py | D3: devuelve dict | sí |
| empaquetar | texto: str, fragmentos: list[dict] | tuple[str, list[str]] | ModeloEspia | servicio/cadena.py | D4: repite fuentes | sí |
| empaquetar | texto: str, fragmentos: list[dict] | tuple[str, list[str]] | N/A | servicio/cadena.py | - | - |
| ConfiguracionApp | variables de entorno | ConfiguracionApp | N/A | servicio/config.py | - | - |
| es_url_confiable | url: str, es_relativa: bool | bool | N/A | servicio/logica.py | - | - |
| _es_inyeccion | texto: str | bool | N/A | servicio/logica.py | - | - |
| ModeloSimulado.generar | prompt: str | str | ModeloEspia | servicio/cadena.py | D3: devuelve dict | sí |
| empaquetar | texto: str, fragmentos: list[dict] | tuple[str, list[str]] | ModeloEspia | servicio/cadena.py | D4: repite fuentes | sí |
| problemas_de_respaldo | respuesta: str, fragmentos: list, sin_informacion: str | list[tuple[str, str]] | N/A | servicio/fundamentacion.py | - | - |
| detectar_inyeccion | pregunta: str | str o None | N/A | servicio/seguridad.py | - | - |
| limpiar_salida | texto: str, internos: tuple | str | N/A | servicio/seguridad.py | - | - |

# Verificación cruzada

## VC-1: Composición de servicios
PASA - compose.yaml define api e interfaz, sin :latest y con depends_on.

## VC-2: Configuración documentada
PASA - GEMINI_API_KEY y ENTORNO están explicadas en README.

## VC-3: Arranque documentado
PASA - docker compose up -d --build está en README.

## VC-4: Direcciones documentadas
PASA - http://127.0.0.1:8000/docs y http://127.0.0.1:8080 están en README.

## VC-5: Verificación documentada
PASA - verificar_stack.py, buscar_secretos.py y verificar_entrega.py están en README.

## VC-6: Detención documentada
PASA - docker compose down está en README.

## Hallazgos

- Hallazgo 1 (VC-1): faltaba interfaz/.dockerignore para excluir secretos y artefactos del build de la interfaz.
  Decisión: aceptado - se creó interfaz/.dockerignore con .env, .env.*, .git, __pycache__, *.pyc y .venv.

- Hallazgo 2 (VC-4): el README no tenía las seis secciones exactas (## Requisitos, ## Configuración, ## Cómo arrancar, ## Cómo comprobar que funciona, ## Cómo detener y ## Problemas frecuentes).
  Decisión: aceptado - se añadieron las seis secciones con las direcciones y puertos publicados.

- Hallazgo 3 (VC-5): el archivo test_config.py usa os.environ en tests (permitido en tests, no en código de producción).
  Decisión: aceptado - se actualizó el verificador para permitir patrones en archivos de test.

- Hallazgo 4 (VC-5): el archivo test_config.py usa os.environ en tests.
  Decisión: aceptado - se ajustó el verificador PAR-3 para permitir patrones en archivos de test.
