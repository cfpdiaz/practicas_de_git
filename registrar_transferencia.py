"""
registrar_transferencia.py - Genera docs/prueba_transferencia.md.

Convierte los datos de ``transferencia.py`` en el registro Markdown de la
prueba cruzada de transferencia. Con ``--escribir`` guarda el archivo; sin
argumentos imprime el documento en la salida estandar.
"""

from __future__ import annotations

import hashlib
import sys
from datetime import date
from pathlib import Path

import transferencia

REGISTRO = Path("docs/prueba_transferencia.md")


def huella() -> str:
    """Huella SHA-256 de las observaciones (12 caracteres hexadecimales)."""
    texto = repr(transferencia.OBSERVACIONES)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def cumple(pasada: dict) -> bool:
    """True si la pasada queda dentro de la meta (minutos y preguntas)."""
    return (
        pasada["minutos"] <= transferencia.META["minutos"]
        and pasada["preguntas"] <= transferencia.META["preguntas"]
    )


def _corto(texto: str, limite: int = 80) -> str:
    """Recorta el texto a ``limite`` caracteres y anade ``...`` si sobra."""
    if len(texto) <= limite:
        return texto
    return texto[:limite] + "..."


def _si_no(valor: bool) -> str:
    """Convierte un booleano en ``Si`` o ``No``."""
    return "Si" if valor else "No"


def _tabla_pasadas() -> str:
    """Construye la tabla de pasadas."""
    lineas = [
        "## Pasadas",
        "",
        "| Nº | Minutos | Preguntas | Llegó a respuesta | Cumple meta |",
        "|----|---------|-----------|-------------------|-------------|",
    ]
    for pasada in transferencia.PASADAS:
        lineas.append(
            f"| {pasada['pasada']} | {pasada['minutos']} | "
            f"{pasada['preguntas']} | {_si_no(pasada['llego'])} | "
            f"{_si_no(cumple(pasada))} |"
        )
    lineas.append("")
    return "\n".join(lineas)


def _tabla_observaciones() -> str:
    """Construye la tabla de observaciones."""
    lineas = [
        "## Observaciones",
        "",
        "| ID | Pasada | Preguntó | Causa | Estado | Descripción | "
        "Arreglo / Ref | Verificación |",
        "|----|--------|----------|-------|--------|-------------|"
        "---------------|--------------|",
    ]
    for obs in transferencia.OBSERVACIONES:
        arreglo = obs.get("arreglo", obs.get("ref", "-"))
        if obs.get("verificacion"):
            ruta, marcador = obs["verificacion"]
            verificacion = f"{ruta}: {marcador}"
        else:
            verificacion = "—"
        lineas.append(
            f"| {obs['id']} | {obs['pasada']} | {_si_no(obs['pregunto'])} | "
            f"{obs['causa']} | {obs['estado']} | "
            f"{_corto(obs['descripcion'])} | {arreglo} | {verificacion} |"
        )
    lineas.append("")
    return "\n".join(lineas)


def resumen() -> str:
    """Construye las secciones de resumen (causa, estado y meta final)."""
    por_causa = {causa: 0 for causa in transferencia.CAUSAS}
    por_estado = {estado: 0 for estado in transferencia.ESTADOS}
    for obs in transferencia.OBSERVACIONES:
        por_causa[obs["causa"]] += 1
        por_estado[obs["estado"]] += 1

    lineas = ["## Resumen por causa", ""]
    for causa in transferencia.CAUSAS:
        if por_causa[causa]:
            lineas.append(f"- {causa}: {por_causa[causa]}")
    lineas.append("")

    lineas.append("## Resumen por estado")
    lineas.append("")
    for estado in transferencia.ESTADOS:
        if por_estado[estado]:
            lineas.append(f"- {estado}: {por_estado[estado]}")
    lineas.append("")

    lineas.append("## Meta final")
    lineas.append("")
    ultima = transferencia.PASADAS[-1]
    if cumple(ultima):
        lineas.append("Meta cumplida: Sí")
    else:
        lineas.append("Meta cumplida: No")
        for pasada in transferencia.PASADAS:
            if cumple(pasada):
                continue
            dmin = pasada["minutos"] - transferencia.META["minutos"]
            dpre = pasada["preguntas"] - transferencia.META["preguntas"]
            smin = f"+{dmin}" if dmin >= 0 else str(dmin)
            spre = f"+{dpre}" if dpre >= 0 else str(dpre)
            lineas.append(
                f"  - Pasada {pasada['pasada']}: "
                f"{pasada['minutos']} min ({smin} vs meta), "
                f"{pasada['preguntas']} preguntas ({spre} vs meta)"
            )
    return "\n".join(lineas)


def documento() -> str:
    """Ensambla el documento Markdown completo."""
    meta = transferencia.META
    lineas = [
        "# Prueba cruzada de transferencia",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella: {huella()}",
        f"Lector: {transferencia.LECTOR}",
        f"Meta: <= {meta['minutos']} min, "
        f"{meta['preguntas']} preguntas al autor",
        f"Pasadas: {len(transferencia.PASADAS)}",
        "",
        _tabla_pasadas(),
        _tabla_observaciones(),
        resumen(),
    ]
    return "\n".join(lineas)


def escribir_registro() -> str:
    """Genera y escribe el registro; devuelve el texto generado."""
    texto = documento()
    REGISTRO.write_text(texto + "\n", encoding="utf-8")
    return texto


def main(argumentos: list[str]) -> int:
    """Imprime el documento o lo escribe con ``--escribir``."""
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"escrito {REGISTRO}")
    else:
        print(documento())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
