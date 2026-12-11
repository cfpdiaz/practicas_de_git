"""
verificar_decisiones.py - Verifica decisiones y limitaciones (DEC-1..DEC-7).

Cruza ``docs/decisiones.md`` y ``docs/limitaciones.md`` con las fuentes
reales del repositorio (matrices, ataques, alucinaciones, riesgos y la
prueba de transferencia) y con el ``README.md``. Termina con ``exit 0``
solo si cumple 7 de 7.
"""

from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

import alucinaciones
import ataques
import matriz_modelo
import matriz_pruebas
import riesgos
import transferencia

DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")
README = Path("README.md")

CAMPOS = (
    "Estado",
    "Contexto",
    "Decisión",
    "Alternativas descartadas",
    "Costo",
)
MINIMO_DECISIONES = 5
MIN_TEXTO = 30

ID_D = re.compile(r"\bD-\d{2}\b")
ID_L = re.compile(r"LIM-\d{2}")

_CAMPO = re.compile(r"^- \*\*(.+?):\*\*\s*(.*)$")
_ENCABEZADO = re.compile(r"^##\s+(D-\d{2})\s+(.*)$")


def leer_decisiones() -> list[dict]:
    """Lee docs/decisiones.md y devuelve una lista de decisiones."""
    decisiones: list[dict] = []
    if not DECISIONES.exists():
        return decisiones
    actual: dict | None = None
    campo_actual: str | None = None
    for linea in DECISIONES.read_text(encoding="utf-8").splitlines():
        m = _ENCABEZADO.match(linea)
        if m:
            actual = {"id": m.group(1), "titulo": m.group(2).strip()}
            decisiones.append(actual)
            campo_actual = None
            continue
        if actual is None:
            continue
        cm = _CAMPO.match(linea)
        if cm:
            campo_actual = cm.group(1)
            actual[campo_actual] = cm.group(2).strip()
            continue
        if (
            campo_actual
            and linea.startswith("  ")
            and not linea.startswith("  -")
        ):
            actual[campo_actual] = (
                actual[campo_actual] + " " + linea.strip()
            ).strip()
    return decisiones


def leer_limitaciones() -> list[dict]:
    """Lee la tabla de docs/limitaciones.md y devuelve una lista de filas."""
    filas: list[dict] = []
    if not LIMITACIONES.exists():
        return filas
    for linea in LIMITACIONES.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.split("|")[1:-1]]
        if len(celdas) < 6:
            continue
        if celdas[0] == "ID" or celdas[0].startswith("---"):
            continue
        filas.append(
            {
                "id": celdas[0],
                "que_no_hace": celdas[1],
                "origen": celdas[2],
                "riesgo": celdas[3],
                "efecto": celdas[4],
                "decision": celdas[5],
            }
        )
    return filas


def declaradas() -> set[str]:
    """Devuelve las limitaciones declaradas como ``fuente:id``."""
    encontradas: set[str] = set()
    for e in ataques.ATAQUES:
        if "hallazgo" in e:
            encontradas.add(f"ataques:{e['id']}")
    for s in alucinaciones.SONDAS:
        if "decision" in s:
            encontradas.add(f"alucinaciones:{s['id']}")
    for m in matriz_modelo.MATRIZ:
        h = m.get("hallazgo")
        if h and h.get("clasificacion") == "limitacion":
            encontradas.add(f"matriz_modelo:{m['id']}")
    for m in matriz_pruebas.MATRIZ:
        h = m.get("hallazgo")
        if h and h.get("clasificacion") == "limitacion":
            encontradas.add(f"matriz_pruebas:{m['id']}")
    for obs in transferencia.OBSERVACIONES:
        if obs.get("causa") == "producto":
            encontradas.add(f"transferencia:{obs['id']}")
    return encontradas


def _origenes_completos(origen: str) -> list[str]:
    """Separa ``a:A, b:B`` en tokens completos ``fuente:id``."""
    return [p.strip() for p in origen.split(",") if p.strip()]


def _origenes_cortos(origen: str) -> list[str]:
    """Separa ``a:A, b:B`` en ids cortos ``A`` y ``B``."""
    cortos = []
    for p in origen.split(","):
        p = p.strip()
        cortos.append(p.split(":", 1)[1] if ":" in p else p)
    return cortos


def decisiones_completas(decisiones: list[dict]) -> tuple[bool, str]:
    """DEC-1: al menos MINIMO_DECISIONES con los 5 campos y Estado vigente."""
    if len(decisiones) < MINIMO_DECISIONES:
        return False, f"menos de {MINIMO_DECISIONES} decisiones"
    for d in decisiones:
        for campo in CAMPOS:
            if not d.get(campo, "").strip():
                return False, f"{d.get('id', '?')}: falta {campo}"
        if d.get("Estado") != "vigente":
            return False, f"{d.get('id', '?')}: Estado no vigente"
    return True, f"{len(decisiones)} decisiones completas"


def costos_reales(decisiones: list[dict]) -> tuple[bool, str]:
    """DEC-2: alternativas descartadas y costo sustantivos (>= MIN_TEXTO)."""
    for d in decisiones:
        for campo in ("Alternativas descartadas", "Costo"):
            if len(d.get(campo, "").strip()) < MIN_TEXTO:
                return False, f"{d.get('id', '?')}: {campo} demasiado corto"
    return True, "alternativas y costos sustantivos"


def readme_cita(decisiones: list[dict]) -> tuple[bool, str]:
    """DEC-3: README cita toda decisión vigente y enlaza los documentos."""
    if not README.exists():
        return False, "falta README.md"
    texto = README.read_text(encoding="utf-8")
    ids = {d["id"] for d in decisiones}
    citados = set(ID_D.findall(texto))
    for d in decisiones:
        if d.get("Estado") == "vigente" and d["id"] not in citados:
            return False, f"{d['id']} no citado en README"
    for cid in citados:
        if cid not in ids:
            return False, f"README cita {cid} inexistente"
    if "docs/decisiones.md" not in texto:
        return False, "README no enlaza docs/decisiones.md"
    if "docs/limitaciones.md" not in texto:
        return False, "README no enlaza docs/limitaciones.md"
    return True, "decisiones citadas y enlazadas en README"


def limitaciones_completas(filas: list[dict]) -> tuple[bool, str]:
    """DEC-4: cruce bidireccional entre declaradas() y docs/limitaciones.md."""
    registradas: set[str] = set()
    for fila in filas:
        registradas.update(_origenes_completos(fila["origen"]))
    todas = declaradas()
    faltan = todas - registradas
    if faltan:
        return False, f"declaradas sin registrar: {sorted(faltan)}"
    sobran = registradas - todas
    if sobran:
        return False, f"registradas sin declarar: {sorted(sobran)}"
    return True, f"{len(todas)} limitaciones registradas"


def limitaciones_utiles(filas: list[dict]) -> tuple[bool, str]:
    """DEC-5: filas útiles (efecto/decidió >= 30, riesgo real y orígenes)."""
    por_id = {r["id"]: r for r in riesgos.RIESGOS}
    for fila in filas:
        if len(fila["efecto"].strip()) < MIN_TEXTO:
            return False, f"{fila['id']}: efecto demasiado corto"
        if len(fila["decision"].strip()) < MIN_TEXTO:
            return False, f"{fila['id']}: decision demasiado corta"
        riesgo = por_id.get(fila["riesgo"])
        if not riesgo:
            return False, f"{fila['id']}: riesgo {fila['riesgo']} no existe"
        if riesgo["estado"] not in ("parcial", "aceptada"):
            return False, (
                f"{fila['id']}: riesgo {fila['riesgo']} estado "
                f"{riesgo['estado']}"
            )
        for corto in _origenes_cortos(fila["origen"]):
            if corto not in riesgo.get("limites", []):
                return False, (
                    f"{fila['id']}: {corto} no listado en "
                    f"{fila['riesgo']}"
                )
    return True, "limitaciones utiles"


def readme_limitaciones(filas: list[dict]) -> tuple[bool, str]:
    """DEC-6: README menciona todas las limitaciones LIM-NN."""
    if not README.exists():
        return False, "falta README.md"
    texto = README.read_text(encoding="utf-8")
    mencionados = set(ID_L.findall(texto))
    for fila in filas:
        if fila["id"] not in mencionados:
            return False, f"{fila['id']} no mencionado en README"
    return True, "limitaciones mencionadas en README"


def transferencia_registrada(filas: list[dict]) -> tuple[bool, str]:
    """DEC-7: observaciones de producto apuntan a su fila y se citan."""
    por_origen: dict[str, str] = {}
    for fila in filas:
        for token in _origenes_completos(fila["origen"]):
            por_origen[token] = fila["id"]
    for obs in transferencia.OBSERVACIONES:
        if obs.get("causa") != "producto":
            continue
        token = f"transferencia:{obs['id']}"
        if token not in por_origen:
            return False, f"{obs['id']} no citado en docs/limitaciones.md"
        if obs.get("ref") != por_origen[token]:
            return False, (
                f"{obs['id']}: ref {obs.get('ref')!r} no apunta a "
                f"{por_origen[token]}"
            )
    return True, "observaciones de producto registradas"


def main() -> int:
    """Imprime las 7 comprobaciones y devuelve 0 si pasan todas."""
    decisiones = leer_decisiones()
    filas = leer_limitaciones()
    comprobaciones = [
        ("DEC-1", "decisiones completas", decisiones_completas(decisiones)),
        ("DEC-2", "costos reales", costos_reales(decisiones)),
        ("DEC-3", "README cita decisiones", readme_cita(decisiones)),
        ("DEC-4", "limitaciones completas", limitaciones_completas(filas)),
        ("DEC-5", "limitaciones utiles", limitaciones_utiles(filas)),
        ("DEC-6", "README cita limitaciones", readme_limitaciones(filas)),
        ("DEC-7", "transferencia registrada", transferencia_registrada(filas)),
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
