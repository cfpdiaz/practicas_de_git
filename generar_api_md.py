"""
generar_api_md.py - Genera docs/api.md con ejemplos reales
ejecutados contra la API.

Uso:
  python generar_api_md.py           -> escribe docs/api.md
  python generar_api_md.py --comprobar -> verifica que docs/api.md
                                         esta al dia
"""

from __future__ import annotations

import contextlib
import json
import os
import sys
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

import ejemplos_api
from servicio.logica import BENEFICIOS
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."

# Expuestos para los tests (monkeypatch).
EJEMPLOS = ejemplos_api.EJEMPLOS
SALUD_CAMPOS = ejemplos_api.SALUD_CAMPOS


def regla(esquema: dict[str, Any]) -> str:
    """Resume minLength/maxLength y pattern de un esquema."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(
            f"{esquema['minLength']} a {esquema['maxLength']} caracteres"
        )
    elif "minLength" in esquema:
        partes.append(f"minimo {esquema['minLength']} caracteres")
    elif "maxLength" in esquema:
        partes.append(f"maximo {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    return ", ".join(partes) if partes else "sin restriccion"


def esquema_de(spec: dict[str, Any], ref: str) -> dict[str, Any]:
    '''Resuelve un $ref dentro de spec["components"]["schemas"].'''
    # ref tiene forma '#/components/schemas/Nombre'
    nombre = ref.split("/")[-1]
    return spec["components"]["schemas"].get(nombre, {})


def curl(ej: dict[str, Any]) -> str:
    """Genera el comando curl para un ejemplo."""
    metodo = ej["metodo"]
    ruta = ej["ruta"]
    if metodo == "GET":
        return f"curl -s {BASE}{ruta}"
    # POST u otro con cuerpo JSON
    cuerpo = json.dumps(ej.get("json", {}), ensure_ascii=False)
    return (
        f"curl -s -X {metodo} {BASE}{ruta} \\\n"
        f"  -H \"Content-Type: application/json\" \\\n"
        f"  -d '{cuerpo}'"
    )


@contextlib.contextmanager
def con_entorno(entorno: dict[str, Any]):
    """Context manager que setea variables de entorno y las restaura."""
    anteriores = {}
    for k, v in entorno.items():
        if k in os.environ:
            anteriores[k] = os.environ[k]
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = str(v)
    try:
        yield
    finally:
        for k in entorno:
            if k in anteriores:
                os.environ[k] = anteriores[k]
            else:
                os.environ.pop(k, None)


def condicion(ej: dict[str, Any]) -> str | None:
    """Devuelve texto de condicion si el ejemplo tiene 'entorno'."""
    if "entorno" not in ej:
        return None
    partes = []
    for k, v in ej["entorno"].items():
        if v is None:
            partes.append(f"sin `{k}`")
        else:
            partes.append(f"{k}={v}")
    return "Condicion: " + ", ".join(partes) + "."


def python_de(ej: dict[str, Any]) -> str:
    """Genera el ejemplo en Python (httpx) para una linea en PowerShell."""
    metodo = ej["metodo"]
    ruta = ej["ruta"]
    json_data = ej.get("json")
    if metodo == "GET":
        return (
            "python -c \"import httpx; "
            f"r=httpx.get('{BASE}{ruta}'); "
            "print(r.status_code, r.json())\""
        )
    cuerpo = json.dumps(json_data, ensure_ascii=False)
    return (
        "python -c \"import httpx, json; "
        f"r=httpx.post('{BASE}{ruta}', json={cuerpo}); "
        "print(r.status_code, r.json())\""
    )


def ejecutar(cliente: TestClient, ej: dict[str, Any]) -> tuple[int, Any]:
    """Ejecuta la peticion y devuelve (status_code, json_response)."""
    entorno = ej.get("entorno", {})
    with con_entorno(entorno):
        r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    try:
        cuerpo = r.json()
    except Exception:
        cuerpo = r.text
    return r.status_code, cuerpo


def ruta_de(ejemplo_ruta: str) -> str:
    """Mapea rutas concretas a su plantilla de OpenAPI."""
    # En este servicio solo hay rutas sin parametros, pero mantenemos
    # la logica para rutas parametrizadas como /envios/{pedido_id}
    if ejemplo_ruta.startswith("/envios/") and ejemplo_ruta != "/envios/":
        return "/envios/{pedido_id}"
    return ejemplo_ruta


def datos_extra(ruta: str) -> str:
    """Genera tablas extra segun la ruta."""
    if ruta == "/salud":
        lineas = ["### Campos de la respuesta", ""]
        lineas.append("| Campo | Significado |")
        lineas.append("|-------|-------------|")
        for campo, significado in ejemplos_api.SALUD_CAMPOS.items():
            lineas.append(f"| {campo} | {significado} |")
        lineas.append("")
        return "\n".join(lineas)

    if ruta == "/consultas":
        lineas = ["### Beneficios cubiertos", ""]
        lineas.append("| Tema | Palabras clave (ejemplos) | Fuente |")
        lineas.append("|------|---------------------------|--------|")
        for b in BENEFICIOS:
            claves_ejemplo = ", ".join(b["claves"][:5])
            if len(b["claves"]) > 5:
                claves_ejemplo += ", ..."
            lineas.append(
                f"| {b['tema']} | {claves_ejemplo} | {b['fuente']} |"
            )
        lineas.append("")
        return "\n".join(lineas)

    return ""


def seccion_ejemplo(cliente: TestClient, ej: dict[str, Any]) -> str:
    """Genera la seccion Markdown para un ejemplo ejecutado."""
    estado, cuerpo = ejecutar(cliente, ej)
    curl_cmd = curl(ej)
    lineas = [
        f"#### {ej['id']}. {ej['titulo']}",
        "",
    ]

    # Condicion si existe
    cond = condicion(ej)
    if cond:
        lineas.append(f"*{cond}*")
        lineas.append("")

    # Bloque curl
    lineas.append("```bash")
    lineas.append(curl_cmd)
    lineas.append("```")
    lineas.append("")

    # Nota para Windows PowerShell + ejemplo en Python
    lineas.append(
        "*En Windows PowerShell, o si prefieres Python:*"
    )
    lineas.append("")
    lineas.append("```bash")
    lineas.append(python_de(ej))
    lineas.append("```")
    lineas.append("")

    # Respuesta
    lineas.append(f"Respuesta: estado **{estado}**.")
    lineas.append("")
    lineas.append("```json")
    lineas.append(json.dumps(cuerpo, indent=2, ensure_ascii=False))
    lineas.append("```")
    lineas.append("")

    return "\n".join(lineas)


def seccion_operacion(
    cliente: TestClient,
    spec: dict[str, Any],
    metodo: str,
    ruta: str,
    op: dict[str, Any],
) -> str:
    """Genera la seccion completa para una operacion (endpoint)."""
    lineas = [f"## {metodo.upper()} {ruta}", ""]

    if op.get("summary"):
        lineas.append(f"{op['summary']}")
        lineas.append("")

    if op.get("description"):
        lineas.append(op["description"])
        lineas.append("")

    # Parametros de ruta (path parameters)
    params_ruta = [
        p for p in op.get("parameters", []) if p.get("in") == "path"
    ]
    if params_ruta:
        lineas.append("### Parametros de ruta")
        lineas.append("")
        lineas.append("| Nombre | Tipo | Requerido | Descripcion |")
        lineas.append("|--------|------|-----------|-------------|")
        for p in params_ruta:
            nombre = p.get("name", "")
            tipo = p.get("schema", {}).get("type", "string")
            requerido = "Si" if p.get("required") else "No"
            desc = p.get("description", "-")
            lineas.append(f"| {nombre} | {tipo} | {requerido} | {desc} |")
        lineas.append("")

    # Cuerpo de peticion (requestBody)
    if "requestBody" in op:
        lineas.append("### Cuerpo de peticion (JSON)")
        lineas.append("")
        req_body = op["requestBody"]
        content = req_body.get("content", {}).get("application/json", {})
        schema_ref = content.get("schema", {})
        if "$ref" in schema_ref:
            schema = esquema_de(spec, schema_ref["$ref"])
        else:
            schema = schema_ref

        # Tabla de campos del requestBody
        if "properties" in schema:
            lineas.append(
                "| Campo | Tipo | Requerido | "
                "Restriccion | Descripcion |"
            )
            lineas.append(
                "|-------|------|-----------|-------------|-------------|"
            )
            required = set(schema.get("required", []))
            for campo, campo_schema in schema.get("properties", {}).items():
                tipo = campo_schema.get("type", "string")
                req = "Si" if campo in required else "No"
                restr = regla(campo_schema)
                desc = campo_schema.get("description", "-")
                lineas.append(
                    f"| {campo} | {tipo} | {req} | {restr} | {desc} |"
                )
            lineas.append("")

    # Datos extra (Beneficios cubiertos, Campos de /salud)
    extra = datos_extra(ruta)
    if extra:
        lineas.append(extra)

    # Respuestas
    lineas.append("### Respuestas")
    lineas.append("")
    lineas.append("| Codigo | Descripcion |")
    lineas.append("|--------|-------------|")
    for codigo, resp in op.get("responses", {}).items():
        desc = resp.get("description", "-")
        if codigo == "200":
            desc = CORRECTA
        lineas.append(f"| {codigo} | {desc} |")
    lineas.append("")

    # Ejemplos que coinciden con este metodo y ruta (plantilla)
    plantilla = ruta_de(ruta)
    ejemplos_op = [
        ej
        for ej in ejemplos_api.EJEMPLOS
        if ej["metodo"].upper() == metodo.upper()
        and ruta_de(ej["ruta"]) == plantilla
    ]
    if ejemplos_op:
        lineas.append("### Ejemplos")
        lineas.append("")
        for ej in ejemplos_op:
            lineas.append(seccion_ejemplo(cliente, ej))

    return "\n".join(lineas)


def seccion_errores(spec: dict[str, Any]) -> str:
    """Documenta el formato unificado de errores (ErrorRespuesta)."""
    lineas = ["## Formato de los errores", ""]
    lineas.append(
        "Todos los errores devuelven un objeto JSON con la estructura "
        "`ErrorRespuesta`:"
    )
    lineas.append("")

    # Intentar leer del spec OpenAPI
    error_schema = spec["components"]["schemas"].get("ErrorRespuesta")
    if not error_schema:
        # Fallback: leer del modelo Pydantic directamente
        from servicio.esquemas import ErrorRespuesta, CampoInvalido

        error_schema = ErrorRespuesta.model_json_schema()
        campo_schema = CampoInvalido.model_json_schema()

    lineas.append("```json")
    lineas.append(json.dumps(error_schema, indent=2, ensure_ascii=False))
    lineas.append("```")
    lineas.append("")

    # Documentar CampoInvalido si esta disponible
    campo_schema = spec["components"]["schemas"].get("CampoInvalido")
    if campo_schema:
        lineas.append(
            "El campo `campos` (opcional) es un array de objetos "
            "`CampoInvalido`:"
        )
        lineas.append("")
        lineas.append("```json")
        lineas.append(json.dumps(campo_schema, indent=2, ensure_ascii=False))
        lineas.append("```")
        lineas.append("")

    lineas.append("**Codigos de error estables:**")
    lineas.append("")
    lineas.append("| Codigo HTTP | Codigo estable | Cuando ocurre |")
    lineas.append("|-------------|----------------|---------------|")
    lineas.append(
        "| 422 | `entrada_invalida` | "
        "Validacion de entrada fallida (campo faltante, "
        "longitud, formato) |"
    )
    lineas.append("| 404 | `no_encontrado` | Recurso no encontrado |")
    lineas.append(
        "| 405 | `metodo_no_permitido` | "
        "Metodo HTTP no permitido en la ruta |"
    )
    lineas.append("| 500 | `error_interno` | Error inesperado del servidor |")
    lineas.append(
        "| 503 | `modelo_no_disponible` | "
        "Modelo real no disponible y sin respaldo |"
    )
    lineas.append("")

    return "\n".join(lineas)


def sin_ejemplos(spec: dict[str, Any]) -> list[str]:
    """Devuelve lista de operaciones sin ejemplo en EJEMPLOS."""
    faltan = []
    for ruta, metodos in spec["paths"].items():
        plantilla = ruta_de(ruta)
        for metodo in metodos:
            if metodo in (
                "get",
                "post",
                "put",
                "patch",
                "delete",
                "head",
                "options",
                "trace",
            ):
                coincide = any(
                    ej["metodo"].upper() == metodo.upper()
                    and ruta_de(ej["ruta"]) == plantilla
                    for ej in ejemplos_api.EJEMPLOS
                )
                if not coincide:
                    faltan.append(f"{metodo.upper()} {ruta}")
    return faltan


def documento() -> str:
    """Ensambla el documento Markdown completo."""
    spec = app.openapi()
    cliente = TestClient(app, raise_server_exceptions=False)

    lineas = [
        "# Referencia de la API",
        "",
        "> Documento generado automaticamente. No editar a mano.",
        "",
        f"Direccion base: {BASE}",
        "",
    ]

    # Operaciones en orden: GET /salud, POST /consultas
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            if metodo in (
                "get",
                "post",
                "put",
                "patch",
                "delete",
                "head",
                "options",
                "trace",
            ):
                lineas.append(
                    seccion_operacion(cliente, spec, metodo, ruta, op)
                )

    lineas.append(seccion_errores(spec))

    return "\n".join(lineas)


def main(argumentos: list[str]) -> int:
    spec = app.openapi()

    # Verificar que todas las operaciones tienen ejemplos
    faltan = sin_ejemplos(spec)
    if faltan:
        print(f"sin ejemplos: {', '.join(faltan)}")
        return 1

    if "--comprobar" in argumentos:
        if not SALIDA.exists():
            print(f"{SALIDA} no existe: ejecuta python generar_api_md.py")
            return 1
        actual = SALIDA.read_text(encoding="utf-8")
        esperado = documento()
        if actual != esperado:
            print(
                f"{SALIDA} esta desactualizado: "
                "ejecuta python generar_api_md.py"
            )
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0

    # Generar y escribir
    texto = documento()
    SALIDA.write_text(texto, encoding="utf-8")
    total = len(ejemplos_api.EJEMPLOS)
    print(f"escrito {SALIDA}: {total} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
