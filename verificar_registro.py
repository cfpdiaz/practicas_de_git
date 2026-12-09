"""
verificar_registro.py - Verifica el registro de ejecución completa (REG-1 a REG-6).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from buscar_secretos import CLAVE_GOOGLE, ASIGNACION

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")

INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"


def reg1_estructura() -> tuple[bool, str]:
    """REG-1: Verifica estructura básica del registro."""
    if not Path("docs/registro_ejecucion.md").exists():
        return False, "Falta docs/registro_ejecucion.md"

    contenido = Path("docs/registro_ejecucion.md").read_text(encoding="utf-8")

    if INICIO not in contenido:
        return False, "Falta <!-- AUTO:INICIO -->"
    if FIN not in contenido:
        return False, "Falta <!-- AUTO:FIN -->"

    secciones_requeridas = ["## Qué se observó", "## Qué no se probó", "## Siguiente paso"]
    for sec in secciones_requeridas:
        if sec not in contenido:
            return False, f"Falta sección: {sec}"

    return True, "Estructura completa con AUTO:INICIO, AUTO:FIN y 3 secciones manuales"


def reg2_manual_completo() -> tuple[bool, str]:
    """REG-2: Verifica que las secciones manuales estén completas (sin [COMPLETAR], >= 40 chars)."""
    contenido = Path("docs/registro_ejecucion.md").read_text(encoding="utf-8")

    # Buscar las secciones manuales después de AUTO:FIN
    partes = contenido.split("<!-- AUTO:FIN -->")
    if len(partes) < 2:
        return False, "No se encuentra contenido después de AUTO:FIN"

    manual = partes[1]

    secciones = ["## Qué se observó", "## Qué no se probó", "## Siguiente paso"]
    for sec in secciones:
        if sec not in manual:
            return False, f"Falta sección manual: {sec}"

        # Extraer contenido de la sección
        inicio = manual.find(sec)
        if inicio == -1:
            return False, f"Sección no encontrada: {sec}"
        inicio += len(sec)
        fin = manual.find("## ", inicio + 1)
        if fin == -1:
            contenido_sec = manual[inicio:].strip()
        else:
            contenido_sec = manual[inicio:fin].strip()

        if "[COMPLETAR]" in contenido_sec:
            return False, f"Sección '{sec}' contiene [COMPLETAR]"

        if len(contenido_sec) < 40:
            return False, f"Sección '{sec}' tiene menos de 40 caracteres ({len(contenido_sec)})"

    return True, "3 secciones manuales completas, sin [COMPLETAR], cada una >= 40 chars"


def reg3_commit_vigente() -> tuple[bool, str]:
    """REG-3: Verifica commit vigente sin cambios sin confirmar."""
    import subprocess

    r = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        return False, "Error al leer commit"
    hash_corto = r.stdout.strip()

    r2 = subprocess.run(
        ["git", "status", "--porcelain", "--", ".", ":!docs/registro_ejecucion.md"],
        capture_output=True, text=True,
    )
    cambios = r2.stdout.strip() != ""
    estado = "con cambios sin confirmar" if cambios else "sin cambios"
    commit_str = f"{hash_corto} ({estado})"

    # Verificar que el hash existe
    r_check = subprocess.run(
        ["git", "cat-file", "-e", f"{hash_corto}^{{commit}}"],
        capture_output=True,
    )
    if r_check.returncode != 0:
        return False, f"Commit {hash_corto} no existe en git"

    # Verificar que no hay archivos modificados fuera de docs/
    r_diff = subprocess.run(
        ["git", "diff", "--name-only", "HEAD"],
        capture_output=True, text=True,
    )
    # Usar hash_corto que ya tenemos
    archivos_modificados = [f for f in r_diff.stdout.strip().splitlines() if f and not f.startswith("docs/")]

    if archivos_modificados:
        return False, f"Commit: {hash_corto} ({estado}) | Hay cambios sin confirmar fuera de docs/: {', '.join(archivos_modificados)}"

    return True, f"Commit: {hash_corto} (sin cambios) | Hash válido y sin cambios pendientes"


def reg4_cifras_coherentes() -> tuple[bool, str]:
    """REG-4: Verifica coherencia de cifras en el registro."""
    from escenarios import ESCENARIOS
    import subprocess

    contenido = Path("docs/registro_ejecucion.md").read_text(encoding="utf-8")

    # Extraer "Escenarios: X de Y cumplidos"
    m = re.search(r"Escenarios:\s*(\d+)\s+de\s*(\d+)\s*cumplidos", contenido)
    if not m:
        return False, "No se encuentra 'Escenarios: X de Y cumplidos'"
    cumplidos_reg = int(m.group(1))
    total_reg = int(m.group(2))

    # Verificar contra ESCENARIOS
    total_esperado = len(ESCENARIOS)
    if total_reg != total_esperado:
        return False, f"Total en registro ({total_reg}) != len(ESCENARIOS) ({total_esperado})"

    # Contar filas de la tabla de escenarios
    filas = re.findall(r"^\| (E-\d+) \| [^|]+ \| (pasa|falla) \|$", Path("docs/registro_ejecucion.md").read_text(encoding="utf-8"), re.MULTILINE)
    if len(filas) != len(ESCENARIOS):
        return False, f"Tabla de escenarios tiene {len(filas)} filas, esperado {len(ESCENARIOS)}"

    # Contar "pasa" en la tabla
    pasa_tabla = sum(1 for _, res in filas if res == "pasa")
    if pasa_tabla != len(ESCENARIOS):
        return False, f"Escenarios 'pasa' en tabla: {pasa_tabla}, esperado {len(ESCENARIOS)}"

    # Verificar "Pruebas automáticas: X pasan, Y fallan" con Y = 0
    m = re.search(r"Pruebas automáticas:\s*(\d+)\s*pasan,\s*(\d+)\s*fallan", Path("docs/registro_ejecucion.md").read_text(encoding="utf-8"))
    if not m:
        return False, "No se encuentra 'Pruebas automáticas: X pasan, Y fallan'"
    fallan = int(m.group(2))
    if fallan != 0:
        return False, f"Pruebas fallan: {fallan}, esperado 0"

    return True, f"Escenarios: {len(ESCENARIOS)} de {len(ESCENARIOS)}, tabla {len(ESCENARIOS)} filas, 0 fallan"


def reg5_respaldos_declarados() -> tuple[bool, str]:
    """REG-5: Verifica que los respaldos declarados se mencionen en 'Qué no se probó'."""
    contenido = Path("docs/registro_ejecucion.md").read_text(encoding="utf-8")

    # Buscar filas con | ... | respaldo | en la tabla de componentes
    # Usar exactamente el patrón: \| ([^|]+) \| respaldo \|
    respaldos = re.findall(r"\| ([^|]+) \| respaldo \|", contenido)

    if not respaldos:
        return True, "No hay componentes con modo 'respaldo' declarados"

    # Verificar que 'Qué no se probó' menciona el nombre del componente y 'respaldo'
    partes = contenido.split("<!-- AUTO:FIN -->")
    if len(partes) < 2:
        return False, "No hay contenido después de AUTO:FIN"

    manual = partes[1]
    idx = manual.find("## Qué no se probó")
    if idx == -1:
        return False, "No se encuentra '## Qué no se probó'"

    fin = manual.find("## ", idx + 1)
    if fin == -1:
        que_no = manual[idx:]
    else:
        que_no = manual[idx:fin]

    for comp in respaldos:
        nombre = comp.strip()
        if nombre.lower() not in que_no.lower():
            return False, f"Componente '{comp}' no mencionado en 'Qué no se probó'"
        if "respaldo" not in que_no.lower():
            return False, f"Palabra 'respaldo' no encontrada en 'Qué no se probó'"

    return True, f"Componentes respaldo ({', '.join(respaldos)}) mencionados en 'Qué no se probó' con 'respaldo'"


def reg6_sin_secretos() -> tuple[bool, str]:
    """REG-6: Verifica que no hay secretos en el registro y .env no está rastreado."""
    import subprocess

    contenido = Path("docs/registro_ejecucion.md").read_text(encoding="utf-8")

    if CLAVE_GOOGLE.search(contenido):
        return False, "CLAVE_GOOGLE detectada en registro"

    # Verificar ASIGNACION (clave=valor) en líneas que no sean .py
    for i, linea in enumerate(Path("docs/registro_ejecucion.md").read_text(encoding="utf-8").splitlines(), 1):
        if ".py" in linea:
            continue
        m = ASIGNACION.search(linea)
        if m:
            return False, f"ASIGNACION detectada en línea {i}: {linea[:80]}"

    # Verificar que .env no está rastreado
    r = subprocess.run(["git", "ls-files", ".env"], capture_output=True, text=True)
    if r.stdout.strip():
        return False, ".env está rastreado por git"

    return True, "Sin secretos en registro y .env no rastreado"


def main() -> int:
    comprobaciones = [
        ("REG-1", "estructura", reg1_estructura),
        ("REG-2", "manual_completo", reg2_manual_completo),
        ("REG-3", "commit_vigente", reg3_commit_vigente),
        ("REG-4", "cifras_coherentes", reg4_cifras_coherentes),
        ("REG-5", "respaldos_declarados", reg5_respaldos_declarados),
        ("REG-6", "sin_secretos", reg6_sin_secretos),
    ]

    cumplidas = 0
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

    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())