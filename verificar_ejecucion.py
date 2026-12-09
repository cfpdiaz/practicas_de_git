"""
verificar_ejecucion.py - Verificación de ejecución de extremo a extremo (Bloque 40 cierra).

Comprueba 5 criterios (EJE-1 a EJE-5):
  EJE-1 (escenarios_completos): >=10 escenarios, sin IDs repetidos, >=4 categorías,
      presencia de "fuera de alcance", "error esperado" y "control".
  EJE-2 (bitacora_completa): docs/bitacora_ajustes.md con columnas requeridas,
      >=2 filas, celdas no vacías, Antes/Después formato "N de M",
      Decisión en ("conservar", "descartar"), al menos 1 conservada con Después > Antes.
  EJE-3 (solucion_responde): /salud responde 200 en interfaz y API.
  EJE-4 (escenarios_cumplen): ee.correr() con 0 fallos.
  EJE-5 (repetible_y_coherente): ee.correr() dos veces con firma igual,
      (cumplidos, total) == Después de última fila conservadora.

Si EJE-3 falla, se detiene sin correr EJE-4 ni EJE-5.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from escenarios import ESCENARIOS


def eje1_escenarios_completos() -> tuple[bool, str]:
    """EJE-1: Verifica escenarios completos."""
    if len(ESCENARIOS) < 10:
        return False, f"menos de 10 escenarios ({len(ESCENARIOS)})"

    ids = [e["id"] for e in ESCENARIOS]
    if len(ids) != len(set(ids)):
        return False, "IDs de escenario repetidos"

    categorias = set(e["categoria"] for e in ESCENARIOS)
    if len(categorias) < 4:
        return False, f"menos de 4 categorías ({len(categorias)})"

    categorias_requeridas = {"fuera de alcance", "error esperado", "control"}
    if not categorias_requeridas.issubset(categorias):
        faltantes = categorias_requeridas - categorias
        return False, f"faltan categorías: {faltantes}"

    return True, f"{len(ESCENARIOS)} escenarios, {len(categorias)} categorías"


def eje2_bitacora_completa() -> tuple[bool, str]:
    """EJE-2: Valida docs/bitacora_ajustes.md."""
    ruta = Path("docs/bitacora_ajustes.md")
    if not ruta.exists():
        return False, "Falta docs/bitacora_ajustes.md"

    contenido = ruta.read_text(encoding="utf-8")
    lineas = contenido.split("\n")

    # Encontrar filas de datos de la tabla (después del encabezado y separador)
    filas_datos = []
    en_tabla = False
    for linea in lineas:
        linea_strip = linea.strip()
        if linea_strip.startswith("| Iteración"):
            en_tabla = True
            continue
        if en_tabla and linea_strip.startswith("|---"):
            continue
        if en_tabla and linea_strip.startswith("|"):
            filas_datos.append(linea_strip)

    if len(filas_datos) < 2:
        return False, f"menos de 2 filas de iteración ({len(filas_datos)})"

    patron_antes_despues = re.compile(r"^(\d+) de (\d+)$")

    for i, fila in enumerate(filas_datos):
        celdas = [c.strip() for c in fila.split("|")[1:-1]]
        if len(celdas) < 7:
            return False, f"Fila {i+1}: menos de 7 columnas"
        if any(not c for c in celdas):
            return False, f"Fila {i+1}: celdas vacías"

        antes_match = patron_antes_despues.match(celdas[4])
        despues_match = patron_antes_despues.match(celdas[5])
        if not antes_match or not despues_match:
            return False, f"Fila {i+1}: formato Antes/Después inválido"

        decision = celdas[6]
        if decision not in ("conservar", "descartar"):
            return False, f"Fila {i+1}: Decisión inválida: {decision}"

    # Verificar al menos 1 iteración conservada con Después > Antes
    conservada_mejorada = False
    for fila in filas_datos:
        celdas = [c.strip() for c in fila.split("|")[1:-1]]
        if celdas[6] == "conservar":
            antes_n = int(re.match(r"(\d+) de (\d+)", celdas[4]).group(1))
            despues_n = int(re.match(r"(\d+) de (\d+)", celdas[5]).group(1))
            if despues_n > antes_n:
                conservada_mejorada = True

    if not conservada_mejorada:
        return False, "no hay iteración conservada con Después > Antes"

    return True, f"{len(filas_datos)} filas de iteración"


def eje3_solucion_responde() -> tuple[bool, str]:
    """EJE-3: Consulta /salud en cada destino de DESTINOS."""
    for nombre, base_url in ee.DESTINOS.items():
        try:
            r = httpx2.get(f"{base_url}/salud", timeout=5)
            if r.status_code != 200:
                return False, f"{nombre} /salud devolvió {r.status_code}"
        except Exception as e:
            return False, f"{nombre} /salud error: {type(e).__name__}: {e}"
    return True, "ambos destinos responden 200 /salud"


def eje4_escenarios_cumplen() -> tuple[bool, str]:
    """EJE-4: Ejecuta ee.correr() y exige 0 fallos."""
    resultado = ee.correr()
    if resultado["fallos"]:
        return False, f"fallos en: {resultado['fallos']}"
    return True, f"{resultado['cumplidos']} de {resultado['total']} escenarios cumplen"


def eje5_repetible_y_coherente() -> tuple[bool, str]:
    """EJE-5: Ejecuta ee.correr() dos veces, verifica firma y compara con bitácora."""
    primera = ee.correr()
    segunda = ee.correr()

    if ee.firma(primera) != ee.firma(segunda):
        return False, "firmas inconsistentes entre corridas"

    # Comparar con Después de última fila conservadora
    ruta = Path("docs/bitacora_ajustes.md")
    contenido = ruta.read_text(encoding="utf-8")
    lineas = contenido.split("\n")

    ultimo_conservar_despues = None
    patron_despues = re.compile(r"(\d+) de (\d+)")

    for linea in lineas:
        linea_strip = linea.strip()
        if not linea_strip.startswith("|") or linea_strip.startswith("|---"):
            continue
        celdas = [c.strip() for c in linea_strip.split("|")[1:-1]]
        if len(celdas) >= 7 and celdas[6] == "conservar":
            m = patron_despues.search(celdas[5])
            if m:
                ultimo_conservar_despues = (int(m.group(1)), int(m.group(2)))

    if ultimo_conservar_despues is None:
        return False, "no se encontró fila conservadora en bitácora"

    if (primera["cumplidos"], primera["total"]) != ultimo_conservar_despues:
        return False, f"({primera['cumplidos']} de {primera['total']}) != {ultimo_conservar_despues}"

    return True, f"corridas consistentes: {primera['cumplidos']} de {primera['total']}"


def ejecutar() -> bool:
    """Ejecuta todas las comprobaciones EJE-1 a EJE-5."""
    comprobaciones = [
        ("EJE-1", "escenarios_completos", eje1_escenarios_completos),
        ("EJE-2", "bitacora_completa", eje2_bitacora_completa),
        ("EJE-3", "solucion_responde", eje3_solucion_responde),
        ("EJE-4", "escenarios_cumplen", eje4_escenarios_cumplen),
        ("EJE-5", "repetible_y_coherente", eje5_repetible_y_coherente),
    ]

    cumplidas = 0
    total = len(comprobaciones)

    for codigo, nombre, fn in comprobaciones:
        try:
            ok, evidencia = fn()
        except Exception as e:
            ok = False
            evidencia = f"excepción: {type(e).__name__}: {e}"

        if ok:
            print(f"PASA {codigo}: {evidencia}")
            cumplidas += 1
        else:
            print(f"FALLA {codigo}: {evidencia}")
            if codigo == "EJE-3":
                break

    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
