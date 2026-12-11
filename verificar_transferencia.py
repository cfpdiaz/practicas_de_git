"""
verificar_transferencia.py - Comprueba la prueba cruzada de transferencia.

Ejecuta 6 comprobaciones (TRA-1 a TRA-6) sobre ``transferencia.py`` y el
registro ``docs/prueba_transferencia.md``. Termina con ``exit 0`` si cumple
6/6, o ``exit 1`` en caso contrario.
"""

from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

import registrar_transferencia as reg
import transferencia

_PATRON_HUELLA = re.compile(r"^Huella: ([0-9a-f]{12})$", re.MULTILINE)
_PATRON_REF = re.compile(r"^LIM-\d{2}$")
_CAMPOS_OBLIGATORIOS = {
    "id",
    "pasada",
    "pregunto",
    "causa",
    "estado",
    "descripcion",
}


def tra1_estructura() -> tuple[bool, str]:
    """TRA-1: campos obligatorios, IDs unicos, causas y estados validos."""
    if not isinstance(transferencia.LECTOR, str) or not transferencia.LECTOR:
        return False, "LECTOR vacio"
    if set(transferencia.META) != {"minutos", "preguntas"}:
        return False, "META debe tener minutos y preguntas"
    if not transferencia.CAUSAS or not transferencia.ESTADOS:
        return False, "CAUSAS o ESTADOS vacios"
    if not transferencia.PASADAS:
        return False, "sin pasadas registradas"
    if not transferencia.OBSERVACIONES:
        return False, "sin observaciones registradas"

    vistos: set[str] = set()
    for obs in transferencia.OBSERVACIONES:
        if not _CAMPOS_OBLIGATORIOS.issubset(obs):
            return False, f"{obs.get('id', '?')}: faltan campos obligatorios"
        if obs["causa"] not in transferencia.CAUSAS:
            return False, f"{obs['id']}: causa invalida {obs['causa']!r}"
        if obs["estado"] not in transferencia.ESTADOS:
            return False, f"{obs['id']}: estado invalido {obs['estado']!r}"
        if obs["id"] in vistos:
            return False, f"id duplicado {obs['id']}"
        vistos.add(obs["id"])
    return True, (
        f"{len(transferencia.PASADAS)} pasadas y "
        f"{len(transferencia.OBSERVACIONES)} observaciones"
    )


def tra2_meta_cumplida() -> tuple[bool, str]:
    """TRA-2: la ultima pasada cumple la meta (reg.cumple)."""
    ultima = transferencia.PASADAS[-1]
    if reg.cumple(ultima):
        return True, "la ultima pasada cumple la meta"
    return False, "la ultima pasada no cumple la meta"


def preguntas_coherentes() -> tuple[bool, str]:
    """TRA-3: preguntas al autor coherentes entre pasadas y observaciones."""
    for pasada in transferencia.PASADAS:
        numero = pasada["pasada"]
        preguntadas = sum(
            1
            for obs in transferencia.OBSERVACIONES
            if obs["pasada"] == numero and obs["pregunto"]
        )
        if preguntadas != pasada["preguntas"]:
            return False, (
                f"pasada {numero}: {pasada['preguntas']} preguntas pero "
                f"{preguntadas} observaciones con pregunto"
            )
    return True, "preguntas al autor coherentes"


def arreglos_aplicados() -> tuple[bool, str]:
    """TRA-4: cada arreglo resuelto esta aplicado (archivo y texto)."""
    for obs in transferencia.OBSERVACIONES:
        if obs["estado"] != "resuelta":
            continue
        verificacion = obs.get("verificacion")
        if not verificacion:
            return False, f"{obs['id']}: resuelta sin verificacion"
        ruta, marcador = verificacion
        archivo = Path(ruta)
        if not archivo.exists():
            return False, f"{obs['id']}: no existe {ruta}"
        if marcador not in archivo.read_text(encoding="utf-8"):
            return False, f"{obs['id']}: falta {marcador!r} en {ruta}"
    return True, "arreglos aplicados en el repositorio"


def productos_declarados() -> tuple[bool, str]:
    """TRA-5: toda observacion de producto esta declarada con ref LIM-xx."""
    for obs in transferencia.OBSERVACIONES:
        if obs["causa"] != "producto":
            continue
        if obs["estado"] != "declarada":
            return False, f"{obs['id']}: producto sin estado declarada"
        ref = obs.get("ref")
        if not ref or not _PATRON_REF.match(ref):
            return False, f"{obs['id']}: ref invalido {ref!r}"
    return True, "observaciones de producto declaradas con ref"


def tra6_registro_vigente() -> tuple[bool, str]:
    """TRA-6: la huella de 12 hex del registro coincide con reg.huella()."""
    if not reg.REGISTRO.exists():
        return False, f"no existe {reg.REGISTRO}"
    texto = reg.REGISTRO.read_text(encoding="utf-8")
    encontrada = _PATRON_HUELLA.search(texto)
    if not encontrada:
        return False, "el registro no tiene una huella de 12 hex"
    if encontrada.group(1) != reg.huella():
        return False, "la huella del registro no coincide con los datos"
    return True, f"registro vigente (huella {encontrada.group(1)})"


def main() -> int:
    """Imprime las 6 comprobaciones y devuelve 0 si todas pasan."""
    comprobaciones = [
        ("TRA-1", "estructura", tra1_estructura()),
        ("TRA-2", "meta cumplida", tra2_meta_cumplida()),
        ("TRA-3", "preguntas coherentes", preguntas_coherentes()),
        ("TRA-4", "arreglos aplicados", arreglos_aplicados()),
        ("TRA-5", "productos declarados", productos_declarados()),
        ("TRA-6", "registro vigente", tra6_registro_vigente()),
    ]
    cumplidas = 0
    for codigo, nombre, (ok, evidencia) in comprobaciones:
        linea = f"{'PASA' if ok else 'FALLA'} {codigo} {nombre}: {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))
        if ok:
            cumplidas += 1
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
