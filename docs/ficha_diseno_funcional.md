# Ficha de Diseño Funcional — Asistente de Beneficios Internos

Asistente conversacional (RAG) que resuelve dudas sobre **beneficios internos**
para **personal nuevo** con perfil **Frontend / Producto** (seguro de salud, días
libres, teletrabajo, bonos, etc.), respondiendo siempre con **citas a la fuente**
documental verificada.

---

## 1. Objetivo

Reducir las consultas repetitivas a Recursos Humanos dando respuestas inmediatas,
verificables y trazables, sin exponer datos personales (PII) en logs ni inventar
información.

## 2. Perfil de usuario

- Personal de reciente ingreso (onboarding).
- Perfiles **Frontend** y **Producto**.
- Preguntas en lenguaje natural, esperando respuesta clara y con fuente.

## 3. Componentes de arquitectura

Los nombres de esta sección coinciden 1:1 con las cajas del diagrama
`docs/diagrama_arquitectura.png`:

| Componente | Responsabilidad | Contenedor |
|---|---|---|
| `Usuario` | Hace la pregunta y recibe la respuesta con fuentes | Fuera de Docker |
| `FastAPI` | API de entrada; valida y responde el HTTP | Docker |
| `Orquestacion` | Coordina recuperación + prompt + respuesta | Docker |
| `Chroma` | Vector store persistido (base de conocimiento de beneficios) | Docker (volumen persistido) |
| `Modelo` | LLM externo que genera la respuesta final | Fuera de Docker |
| `.env` | Variables de entorno; la clave se inyecta **al arrancar** (no va en la imagen) | Host |

## 4. Flujo de datos

1. `Usuario` → `FastAPI`: `pregunta`.
2. `FastAPI` → `Orquestacion`: `consulta`.
3. `Orquestacion` → `Chroma`: `busqueda`.
4. `Chroma` → `Orquestacion`: `fragmentos con fuente`.
5. `Orquestacion` → `Modelo`: `prompt`.
6. `Modelo` → `Orquestacion`: `respuesta`.
7. `Orquestacion` → `FastAPI`: `JSON`.
8. `FastAPI` → `Usuario`: `respuesta y fuentes`.
9. `.env` → `Docker`: `clave, al arrancar`.

## 5. Consideraciones de seguridad y gobernanza

- La **clave de API** vive en `.env` y se inyecta al arrancar el contenedor; nunca
  se embebe en la imagen Docker.
- `Chroma` usa un **volumen persistido** para no perder el índice entre reinicios.
- La respuesta cita **la fuente literal** de cada fragmento recuperado.
- El logging es estructurado y **no registra PII** (solo `pregunta_sha256` y
  `pregunta_len`).
