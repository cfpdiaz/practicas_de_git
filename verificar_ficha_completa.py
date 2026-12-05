"""
verificar_ficha_completa.py - Verificador de 5 capas del Bloque 34.

Capas:
1. ``verificar`` (secciones 1 a 3, delegado en ``verificar_ficha``).
2. ``verificar_pendientes`` (secciones 4 y 5 completadas, sin ``[PENDIENTE``).
3. ``verificar_criterios`` (criterios de aceptación de la Sección 4).
4. ``verificar_plan`` (plan por hitos de la Sección 5).
5. ``verificar_revision`` (registro de revisión de alcance).

Imprime ``"Ficha verificada: las cinco secciones son coherentes"`` cuando todo pasa.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

from ficha_datos import patron_ca, patron_h
from verificar_ficha import RUTA, leer_secciones, verificar

RAIZ = Path(__file__).resolve().parent
FICHA = RAIZ / RUTA
REVISION = RAIZ / "docs" / "revision_alcance.md"

PALABRAS_TECH = ["chroma", "fastapi", "orquestacion", "docker", "modelo", "llm", ".env"]

NEGATIVOS = ["fuera de", "vacía", "vacío", "inyección", "inyeccion", "sin contexto", "rechaz"]


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


def verificar_pendientes(texto: str) -> tuple[list[str], list[str]]:
    """Las secciones 4 y 5 deben existir y ya no tener ``[PENDIENTE``."""
    errores: list[str] = []
    avisos: list[str] = []
    secciones = leer_secciones(texto)
    for n in (4, 5):
        if n not in secciones:
            errores.append(f"Sección {n}: no encontrada")
        elif "[PENDIENTE" in secciones[n][1]:
            errores.append(f"Sección {n}: aún tiene [PENDIENTE")
    return errores, avisos


def verificar_criterios(texto: str) -> tuple[list[str], list[str]]:
    """Valida los criterios de aceptación de la Sección 4."""
    errores: list[str] = []
    avisos: list[str] = []
    secciones = leer_secciones(texto)

    sec2 = secciones.get(2, ("", ""))[1]
    sec4 = secciones.get(4, ("", ""))[1]

    rfs = sorted(set(re.findall(r"RF-\d{2}", sec2)))
    rnfs = sorted(set(re.findall(r"RNF-\d{2}", sec2)))
    criterios = re.findall(patron_ca, sec4)  # [(CA, REF, texto)]

    if not criterios:
        errores.append("Sección 4: no se encontraron criterios CA-NN")

    ca_refs = [ref for _, ref, _ in criterios]

    for rf in rfs:
        if rf not in ca_refs:
            errores.append(f"Sección 4: el {rf} no tiene criterio de aceptación")
    for rnf in rnfs:
        if rnf not in ca_refs:
            errores.append(f"Sección 4: el {rnf} no tiene criterio de aceptación")

    negativos = 0
    for ca, _, cuerpo in criterios:
        norm = _normalizar(cuerpo)
        tiene_numero = bool(re.search(r"\d", cuerpo))
        tiene_cita = bool(re.search(r'"[^"]+"', cuerpo))
        if not (tiene_numero or tiene_cita):
            avisos.append(f"{ca}: no contiene número ni texto entre comillas")
        for palabra in PALABRAS_TECH:
            if re.search(rf"\b{re.escape(palabra)}\b", norm):
                avisos.append(f"{ca}: menciona tecnología de implementación ('{palabra}')")
        if any(k in norm for k in NEGATIVOS):
            negativos += 1

    if negativos < 2:
        errores.append(f"Sección 4: se requieren al menos 2 casos negativos (encontrados {negativos})")

    return errores, avisos


def verificar_plan(texto: str) -> tuple[list[str], list[str]]:
    """Valida el plan por hitos de la Sección 5."""
    errores: list[str] = []
    avisos: list[str] = []
    secciones = leer_secciones(texto)

    sec2 = secciones.get(2, ("", ""))[1]
    sec4 = secciones.get(4, ("", ""))[1]
    sec5 = secciones.get(5, ("", ""))[1]

    if "Horas disponibles: 20 h" not in sec5:
        errores.append("Sección 5: falta 'Horas disponibles: 20 h'")
    if "Margen de imprevistos: 4 h" not in sec5:
        errores.append("Sección 5: falta 'Margen de imprevistos: 4 h'")

    rfs = sorted(set(re.findall(r"RF-\d{2}", sec2)))
    cas = sorted(set(re.findall(r"CA-\d{2}", sec4)))
    hitos = re.findall(patron_h, sec5)  # [(H, horas, desc)]

    if len(hitos) != 5:
        errores.append(f"Sección 5: se requieren 5 hitos (encontrados {len(hitos)})")

    horas = sum(float(h.replace(",", ".")) for _, h, _ in hitos)
    if horas > 16.0:
        errores.append(f"Sección 5: las horas planificadas ({horas:g} h) superan el tope de 16 h")

    rf_cubiertos = set()
    ca_comprobados = set()
    for hito, _, desc in hitos:
        rf_cubiertos.update(re.findall(r"RF-\d{2}", desc))
        ca_comprobados.update(re.findall(r"CA-\d{2}", desc))

    for rf in rfs:
        if rf not in rf_cubiertos:
            errores.append(f"Sección 5: el {rf} no está cubierto por ningún hito")
    for ca in cas:
        if ca not in ca_comprobados:
            errores.append(f"Sección 5: el {ca} no es comprobado por ningún hito")

    return errores, avisos


def verificar_revision(texto: str) -> tuple[list[str], list[str]]:
    """Valida el registro de revisión de alcance (docs/revision_alcance.md)."""
    errores: list[str] = []
    avisos: list[str] = []

    patron = r"(?m)^- Hallazgo \d+(?: \([^)]*\))?: .+$"
    hallazgos = re.findall(patron, texto)
    decisiones = re.findall(r"(?m)^  Decisión: (?:aceptado|rechazado|aplazado)\b", texto)

    if len(hallazgos) < 3:
        errores.append(f"Revision: se requieren al menos 3 hallazgos (encontrados {len(hallazgos)})")
    if len(decisiones) < len(hallazgos):
        errores.append(
            f"Revision: faltan decisiones (hallazgos={len(hallazgos)}, decisiones={len(decisiones)})"
        )

    return errores, avisos


def main() -> int:
    if not FICHA.exists():
        print(f"ERROR: no existe {FICHA}")
        return 1

    texto = FICHA.read_text(encoding="utf-8")

    errores: list[str] = []
    avisos: list[str] = []

    for funcion in (verificar, verificar_pendientes, verificar_criterios, verificar_plan):
        e, a = funcion(texto)
        errores += e
        avisos += a

    if REVISION.exists():
        e, a = verificar_revision(REVISION.read_text(encoding="utf-8"))
        errores += e
        avisos += a
    else:
        errores.append("Falta docs/revision_alcance.md")

    if errores or avisos:
        print("verificar_ficha_completa.py: problemas detectados:")
        for error in errores:
            print(f"  [error] {error}")
        for aviso in avisos:
            print(f"  [aviso] {aviso}")
        return 1

    print("Ficha verificada: las cinco secciones son coherentes")
    print(f"{len(errores)} errores, {len(avisos)} avisos")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
