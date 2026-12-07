"""
verificar_entrega.py - Verificación final de la entrega (7 comprobaciones ENT-1..ENT-7).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

SECCIONES = [
    "## Requisitos",
    "## Configuración",
    "## Cómo arrancar",
    "## Cómo comprobar que funciona",
    "## Cómo detener",
    "## Problemas frecuentes",
]


def _compose_config() -> dict | None:
    r = subprocess.run(
        ["docker", "compose", "config", "--format", "json"],
        capture_output=True,
        text=True,
        cwd=str(RAIZ),
    )
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return None


def ent1_composicion_valida() -> tuple[bool, str]:
    conf = _compose_config()
    if conf is None:
        return False, "docker compose config falló"
    servicios = conf.get("services", {})
    if len(servicios) < 2:
        return False, f"menos de 2 servicios ({len(servicios)})"
    for nombre, svc in servicios.items():
        if ":latest" in svc.get("image", ""):
            return False, f"servicio {nombre} usa :latest"
    if not any(svc.get("depends_on") for svc in servicios.values()):
        return False, "ningún servicio tiene depends_on"
    return True, f"{len(servicios)} servicios, sin :latest, con depends_on"


def ent2_readme_con_secciones() -> tuple[bool, str]:
    texto = (RAIZ / "README.md").read_text(encoding="utf-8")
    faltantes = [s for s in SECCIONES if s not in texto]
    if faltantes:
        return False, f"faltan secciones: {faltantes}"
    return True, "6 secciones presentes"


def ent3_variables_documentadas() -> tuple[bool, str]:
    ejemplo = (RAIZ / ".env.example").read_text(encoding="utf-8")
    nombres = re.findall(r"^([A-Z][A-Z0-9_]*)=\s*", ejemplo, re.MULTILINE)
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    faltantes = [n for n in nombres if n not in readme]
    if faltantes:
        return False, f"variables no documentadas: {faltantes}"
    return True, f"{len(nombres)} variables documentadas"


def ent4_archivos_existentes() -> tuple[bool, str]:
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    refs = set(re.findall(r"`([^`\s]+\.(?:py|yaml|yml|md|txt|example))`", readme))
    faltantes = []
    for ref in sorted(refs):
        if ref.startswith("./"):
            ref = ref[2:]
        if ref.rsplit("/", 1)[-1] == ".env":
            continue
        if not (RAIZ / ref).exists():
            faltantes.append(ref)
    if faltantes:
        return False, f"archivos citados inexistentes: {faltantes}"
    return True, f"{len(refs)} archivos citados existen"


def ent5_puertos_documentados() -> tuple[bool, str]:
    conf = _compose_config()
    if conf is None:
        return False, "docker compose config falló"
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    puertos = set()
    for svc in conf.get("services", {}).values():
        for p in svc.get("ports", []):
            if isinstance(p, dict):
                publicado = str(p.get("published", ""))
            elif isinstance(p, str):
                publicado = p.split(":", 1)[0]
            else:
                continue
            if publicado:
                puertos.add(publicado)
    faltantes = [p for p in sorted(puertos) if p not in readme]
    if faltantes:
        return False, f"puertos no documentados: {faltantes}"
    return True, f"puertos documentados: {sorted(puertos)}"


def ent6_revision_valida() -> tuple[bool, str]:
    ruta = RAIZ / "docs" / "verificacion_cruzada.md"
    if not ruta.exists():
        return False, "docs/verificacion_cruzada.md no existe"
    texto = ruta.read_text(encoding="utf-8")

    for marca in ("Revisor:", "Repositorio revisado:", "Fecha:", "Se siguió únicamente: README.md"):
        if marca not in texto:
            return False, f"falta '{marca}'"

    criterios: dict[str, str] = {}
    for c in range(1, 7):
        m = re.search(rf"^- VC-{c} \([^)]+\): (\w+) - .+$", texto, re.MULTILINE)
        if not m:
            return False, f"falta el criterio VC-{c}"
        estado = m.group(1)
        if estado not in ("PASA", "FALLA"):
            return False, f"VC-{c} estado inválido: {estado}"
        criterios[f"VC-{c}"] = estado

    hallazgos = re.findall(
        r"^- Hallazgo \d+ \((VC-\d)\): .+\n  Decisión: (\w+) - .+$",
        texto,
        re.MULTILINE,
    )

    for _, decision in hallazgos:
        if decision not in ("aceptado", "rechazado", "aplazado"):
            return False, f"decisión inválida: {decision}"

    fallas = {vc for vc, estado in criterios.items() if estado == "FALLA"}
    hallazgos_vc = {vc for vc, _ in hallazgos}
    for vc in fallas:
        if vc not in hallazgos_vc:
            return False, f"{vc} está FALLA sin hallazgo"

    if not hallazgos and "Sin hallazgos" not in texto:
        return False, "sin hallazgos y falta 'Sin hallazgos'"

    return True, f"{len(criterios)} criterios, {len(hallazgos)} hallazgos"


def ent7_sin_secretos() -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, "buscar_secretos.py"],
        capture_output=True,
        text=True,
        cwd=str(RAIZ),
    )
    return r.returncode == 0, f"buscar_secretos.py returncode={r.returncode}"


def main() -> int:
    comprobaciones = [
        ("ENT-1 composición válida", ent1_composicion_valida),
        ("ENT-2 README con secciones", ent2_readme_con_secciones),
        ("ENT-3 variables documentadas", ent3_variables_documentadas),
        ("ENT-4 archivos existentes", ent4_archivos_existentes),
        ("ENT-5 puertos documentados", ent5_puertos_documentados),
        ("ENT-6 revisión válida", ent6_revision_valida),
        ("ENT-7 sin secretos", ent7_sin_secretos),
    ]

    cumplidas = 0
    for nombre, funcion in comprobaciones:
        ok, evidencia = funcion()
        print(f"{'PASA ' if ok else 'FALLA'} {nombre}")
        print(f"      {evidencia}")
        if ok:
            cumplidas += 1

    print(f"{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
