# Verificación cruzada del despliegue

Revisor: Autor (autorrevisión)
Repositorio revisado: asistente-soporte (rama main)
Fecha: 2026-12-06
Se siguió únicamente: README.md

Nota: esta verificación se realizó como autorrevisión diferida/controlada,
siguiendo únicamente README.md y sin modificar los criterios VC-1 a VC-6.

## Resultado por criterio

- VC-1 (composición de servicios): PASA - compose.yaml define api e interfaz, sin :latest y con depends_on.
- VC-2 (configuración documentada): PASA - GEMINI_API_KEY y ENTORNO están explicadas en README.
- VC-3 (arranque documentado): PASA - docker compose up -d --build está en README.
- VC-4 (direcciones documentadas): PASA - http://127.0.0.1:8000/docs y http://127.0.0.1:8080 están en README.
- VC-5 (verificación documentada): PASA - verificar_stack.py, buscar_secretos.py y verificar_entrega.py están en README.
- VC-6 (detención documentada): PASA - docker compose down está en README.

## Hallazgos

- Hallazgo 1 (VC-1): faltaba interfaz/.dockerignore para excluir secretos y artefactos del build de la interfaz.
  Decisión: aceptado - se creó interfaz/.dockerignore con .env, .env.*, .git, __pycache__, *.pyc y .venv.

- Hallazgo 2 (VC-4): el README no tenía las seis secciones exactas (## Requisitos, ## Configuración, ## Cómo arrancar, ## Cómo comprobar que funciona, ## Cómo detener y ## Problemas frecuentes).
  Decisión: aceptado - se añadieron las seis secciones con las direcciones y puertos publicados.
