"""
resumen_ficha.py - Resumen objetivo de la ficha de diseño funcional.

Importa ``RUTA`` y ``cargar`` desde ``ficha_datos`` e imprime: RF, RNF, alcance,
criterios de aceptación, imprescindibles, RNF sin criterio, hitos y horas
planificadas vs tope, criterios que ningún hito comprueba e hitos sin criterio.
"""

from __future__ import annotations

import re
import sys

from ficha_datos import RUTA, cargar


def main() -> None:
    datos = cargar(RUTA)

    rfs = datos["rfs"]
    rnfs = datos["rnfs"]
    imprescindibles = datos["imprescindibles"]
    criterios = datos["criterios"]  # [(CA, REF, texto)]
    hitos = datos["hitos"]  # [(H, horas, desc)]

    ca_ids = [ca for ca, _, _ in criterios]
    ca_refs = [ref for _, ref, _ in criterios]

    rnf_sin_criterio = [rnf for rnf in rnfs if rnf not in ca_refs]

    horas_planificadas = sum(float(h.replace(",", ".")) for _, h, _ in hitos)
    tope = datos["horas_disponibles"] - datos["margen_imprevistos"]

    # CAs mencionados en los hitos (texto "Se comprueba con: CA-..")
    ca_en_hitos = set()
    for _, _, desc in hitos:
        ca_en_hitos.update(re.findall(r"CA-\d{2}", desc))
    ca_sin_hito = [ca for ca in ca_ids if ca not in ca_en_hitos]

    hitos_sin_criterio = [h for h, _, desc in hitos if not re.search(r"CA-\d{2}", desc)]

    print("=== Resumen de la ficha ===")
    print(f"RF  : {', '.join(rfs)}")
    print(f"RNF : {', '.join(rnfs)}")
    print(f"Imprescindibles: {', '.join(imprescindibles)}")
    print(f"Criterios (CA): {', '.join(ca_ids)}")
    print(f"RNF sin criterio: {', '.join(rnf_sin_criterio) if rnf_sin_criterio else 'ninguno'}")
    print(f"Hitos: {', '.join(h for h, _, _ in hitos)}")
    print(f"Horas planificadas: {horas_planificadas:g} h (tope: {tope:g} h)")
    print(f"Criterios sin hito: {', '.join(ca_sin_hito) if ca_sin_hito else 'ninguno'}")
    print(f"Hitos sin criterio: {', '.join(hitos_sin_criterio) if hitos_sin_criterio else 'ninguno'}")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    main()
