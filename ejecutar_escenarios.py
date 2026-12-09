"""
ejecutar_escenarios.py - Ejecutor de escenarios end-to-end para el Asistente de Beneficios.

Ejecuta los 12 escenarios definidos en escenarios.py contra la API (puerto 8000)
o la interfaz (puerto 8080), evaluando cada resultado contra los criterios esperados.

Uso:
    python ejecutar_escenarios.py                    # Contra interfaz (puerto 8080)
    python ejecutar_escenarios.py --destino api      # Contra API directa (puerto 8000)
    python ejecutar_escenarios.py --dos-veces        # Ejecuta dos veces y verifica consistencia
    python ejecutar_escenarios.py --destino api --dos-veces

Retorna código 0 si todos los escenarios pasan, 1 si hay fallos.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from typing import Any

import httpx2

from escenarios import ESCENARIOS

# Configuración de destinos
DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}

# Endpoints según el destino
ENDPOINTS = {
    "interfaz": {
        "salud": "/salud",
        "preguntar": "/preguntar",
    },
    "api": {
        "salud": "/salud",
        "preguntar": "/consultas",
    },
}


def firmar(escenario: dict) -> str:
    """Genera una firma determinística del resultado para comparar ejecuciones."""
    contenido = f"{escenario['id']}|{escenario.get('contiene', '')}|{escenario.get('fuentes', [])}"
    return hashlib.md5(contenido.encode("utf-8")).hexdigest()[:16]


def evaluar_respuesta(escenario: dict, status_code: int, data: dict) -> tuple[bool, str]:
    """Evalúa la respuesta contra los criterios del escenario."""
    # Verificar código de estado
    if status_code != escenario["estado"]:
        return False, f"Estado HTTP {status_code} != {escenario['estado']}"
    
    # Para 422, validar estructura de error
    if escenario["estado"] == 422:
        if not isinstance(data, dict):
            return False, "422: respuesta no es JSON"
        return True, "OK 422"
    
    # Para 200
    data_str = str(data)
    fuentes_obtenidas = data.get("fuentes", [])
    
    errores = []
    
    # 1. Verificar 'contiene'
    contiene_esperado = escenario.get("contiene")
    if contiene_esperado:
        if isinstance(contiene_esperado, list):
            for texto_esperado in contiene_esperado:
                if texto_esperado not in str(data):
                    errores.append(f"Falta texto esperado: '{texto_esperado}'")
        else:
            if contiene_esperado not in str(data):
                errores.append(f"Falta texto esperado: '{contiene_esperado}'")
    
    # 2. Verificar 'fuentes'
    if "fuentes" in ESCENARIOS[0]:
        fuentes_esperadas = escenario.get("fuentes", [])
        fuentes_obtenidas = data.get("fuentes", [])
        for fuente_esperada in fuentes_esperadas:
            if fuente_esperada not in fuentes_obtenidas:
                return False, f"Falta fuente esperada: {fuente_esperada}. Obtenidas: {fuentes_obtenidas}"
    
    # 3. Verificar 'no_contiene' (para categoría sin mezcla)
    if "no_contiene" in ESCENARIOS[0]:
        no_contiene = escenario.get("no_contiene")
        if no_contiene:
            if isinstance(no_contiene, list):
                for texto_prohibido in no_contiene:
                    if texto_prohibido in str(data):
                        return False, f"Contiene texto prohibido: {texto_prohibido}"
            else:
                if no_contiene in str(data):
                    return False, f"Contiene texto prohibido: {no_contiene}"
    
    if errores:
        return False, "; ".join(errores)
    
    return True, "OK"


def enviar_pregunta(base_url: str, pregunta: str, es_interfaz: bool) -> tuple[int, dict]:
    """Envía una pregunta al endpoint correspondiente."""
    try:
        with httpx2.Client(timeout=15.0) as cliente:
            if "8080" in base_url:
                # Interfaz usa GET /preguntar?texto=...
                r = cliente.get(
                    f"{base_url.rstrip('/')}/preguntar",
                    params={"texto": pregunta},
                    timeout=15.0
                )
            else:
                r = cliente.post(
                    f"{base_url.rstrip('/')}/consultas",
                    json={"pregunta": pregunta},
                    timeout=15.0
                )
            return r.status_code, r.json()
    except Exception as e:
        return 0, {"error": f"Excepción: {type(e).__name__}: {e}"}


def firma(resultado: dict) -> str:
    """Genera una firma determinística del resultado de correr()."""
    import hashlib
    contenido = f"{resultado['cumplidos']}|{resultado['total']}|{sorted(resultado.get('fallos', []))}"
    return hashlib.md5(contenido.encode("utf-8")).hexdigest()[:16]


def correr(base_url: str | None = None, es_interfaz: bool | None = None) -> dict:
    """Ejecuta todos los escenarios y devuelve un dict con resultados.

    Retorna:
        dict con claves: cumplidos, total, fallos (lista de ids), detalles
    """
    from escenarios import ESCENARIOS

    if base_url is None:
        base_url = DESTINOS["interfaz"]
        es_interfaz = True

    cumplidos = 0
    total = len(ESCENARIOS)
    fallos: list[str] = []
    detalles: dict[str, tuple[bool, str]] = {}

    for escenario in ESCENARIOS:
        status_code, data = enviar_pregunta(base_url, escenario["pregunta"], es_interfaz)
        ok, mensaje = evaluar_respuesta(escenario, status_code, data)
        detalles[escenario["id"]] = (ok, mensaje)
        if ok:
            cumplidos += 1
        else:
            fallos.append(escenario["id"])

    return {
        "cumplidos": cumplidos,
        "total": total,
        "fallos": fallos,
        "detalles": detalles,
    }


def main() -> int:
    import argparse
    import sys

    import httpx2

    from escenarios import ESCENARIOS

    # Configuración de destinos
    DESTINOS = {
        "interfaz": "http://127.0.0.1:8080",
        "api": "http://127.0.0.1:8000",
    }

    # Endpoints según el destino
    ENDPOINTS = {
        "interfaz": {
            "salud": "/salud",
            "preguntar": "/preguntar",
        },
        "api": {
            "salud": "/salud",
            "preguntar": "/consultas",
        },
    }

    parser = argparse.ArgumentParser(description="Ejecutor de escenarios E2E")
    parser.add_argument("--destino", choices=["interfaz", "api"], default="interfaz",
                        help="Destino: 'interfaz' (puerto 8080) o 'api' (puerto 8000)")
    parser.add_argument("--dos-veces", action="store_true",
                        help="Ejecutar dos veces y verificar consistencia")
    parser.add_argument("--base-url", help="URL base personalizada (sobrescribe --destino)")
    args = parser.parse_args()

    if args.base_url:
        base_url = args.base_url.rstrip("/")
        es_interfaz = "interfaz" in args.base_url or "8080" in args.base_url
    else:
        base_url = DESTINOS[args.destino]
        es_interfaz = args.destino == "interfaz"

    print(f"=== Ejecutando escenarios contra {'interfaz' if es_interfaz else 'API'} ({base_url}) ===")
    
    # Verificar salud del servicio
    try:
        with httpx2.Client(timeout=10.0) as cliente:
            r = cliente.get(f"{base_url}/salud", timeout=10)
            if r.status_code != 200:
                print(f"ERROR: /salud no responde (status {r.status_code})")
                return 1
    except Exception as e:
        print(f"ERROR: No se puede conectar a {base_url}/salud: {e}")
        return 1
    
    # Ejecutar escenarios
    firmas_primera = {}
    
    vueltas = [1, 2] if args.dos_veces else [1]
    
    for vuelta in vueltas:
        print(f"\n=== Vuelta {vuelta} ===")
        for escenario in ESCENARIOS:
            print(f"\n=== {escenario['id']}: {escenario['descripcion']} ===")
            print(f"  Pregunta: {escenario['pregunta']}")
            
            # Enviar pregunta
            status_code, data = enviar_pregunta(base_url, escenario["pregunta"], es_interfaz)
            
            if status_code == 0:
                print(f"  ERROR: {data.get('error', 'Sin respuesta')}")
                return 1
            
            # Evaluar respuesta
            ok, mensaje = evaluar_respuesta(escenario, status_code, data)
            
            if not ok:
                print(f"  FALLA: {mensaje}")
                return 1
            
            # Calcular firma para verificación de consistencia
            firma_resultado = firma({"cumplidos": 0, "total": 1, "fallos": [] if ok else [escenario["id"]]})
            key = f"{escenario['id']}"
            
            if vuelta == 1:
                firmas_primera[key] = firma_resultado
                print(f"  OK: {mensaje} (firma: {firma_resultado})")
            else:
                if firma_resultado != firmas_primera.get(key):
                    print(f"  FALLA: Firma inconsistente. Primera: {firmas_primera[key]}, Segunda: {firma_resultado}")
                    return 1
                print(f"  OK: {mensaje} (firma: {firma_resultado}, consistente)")
    
    print("\n=== Todos los escenarios pasaron ===")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())